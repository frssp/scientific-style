#!/usr/bin/env python3
"""Local / in-house server for the scientific-style writing UI.

Serves the page and forwards its prompts to an LLM, so API keys stay on the server
and any OpenAI-compatible endpoint (vLLM, Ollama, LiteLLM, an in-house gateway) can be used.
Standard library only; pypdf or python-docx are used for uploads when installed.

    # OpenAI-compatible endpoint (in-house gateway, vLLM, Ollama, OpenAI)
    SS_API_KEY=... python3 webapp/server.py --backend openai \
        --base-url http://llm.internal:8000/v1 --model my-model

    # Anthropic API
    ANTHROPIC_API_KEY=... python3 webapp/server.py --backend anthropic --model claude-sonnet-5-5

    # No LLM: canned answers, for trying the UI
    python3 webapp/server.py --backend mock

Then open http://127.0.0.1:8765. Use --host 0.0.0.0 to serve a team (there is no login;
put it behind your usual reverse proxy / SSO if the network is shared).
"""
import argparse
import io
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL_DIR = HERE.parent / "skills" / "scientific-style"
MAX_UPLOAD = 40 * 1024 * 1024


def skill_bundle():
    def read(p):
        f = SKILL_DIR / p
        return f.read_text(encoding="utf-8") if f.exists() else ""
    skill = read("SKILL.md")
    skill = re.sub(r"^---\n.*?\n---\n", "", skill, flags=re.S)  # drop front matter
    return {"skill": skill, "korean": read("references/korean-authors.md"),
            "journal": read("references/journal-guidance.md")}


def render_page(backend_info):
    """index.html with core.js, the skill text and the backend info inlined (one self-contained page)."""
    html = (HERE / "index.html").read_text(encoding="utf-8")
    core = (HERE / "core.js").read_text(encoding="utf-8")
    bundle = dict(skill_bundle(), backend=backend_info)
    data = json.dumps(bundle, ensure_ascii=False).replace("<", "\\u003c")
    demo = (HERE / "demo.json").read_text(encoding="utf-8").replace("<", "\\u003c")
    html = html.replace('<script src="core.js"></script>', "<script>\n" + core + "\n</script>")
    return html.replace("__SKILL_BUNDLE__", data).replace("__DEMO__", demo)


# ---------------------------------------------------------------------------
# LLM backends
# ---------------------------------------------------------------------------
class BackendError(Exception):
    pass


# urllib follows HTTP(S)_PROXY from the environment. On a company network that often sends
# requests for an in-house LLM to the outbound proxy, which refuses them; --no-proxy turns it off.
OPENER = urllib.request.build_opener()


def proxy_for(url):
    proxies = urllib.request.getproxies()
    host = urllib.parse.urlsplit(url).hostname or ""
    if OPENER_PROXY_OFF:
        return None
    if urllib.request.proxy_bypass(host):
        return None
    return proxies.get(urllib.parse.urlsplit(url).scheme)


OPENER_PROXY_OFF = False


def _post_json(url, payload, headers, timeout):
    req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"),
                                 headers={"Content-Type": "application/json", **headers}, method="POST")
    try:
        with OPENER.open(req, timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")[:800]
        raise BackendError(f"LLM endpoint returned HTTP {e.code}: {body}")
    except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
        px = proxy_for(url)
        hint = (f" The request went through the proxy {px}; if the endpoint is on the internal network, "
                "restart with --no-proxy or add its host to NO_PROXY.") if px else ""
        raise BackendError(f"cannot reach LLM endpoint {url}: {getattr(e, 'reason', e)}.{hint}")


class OpenAIBackend:
    """Any server that speaks POST {base_url}/chat/completions."""
    name = "openai"

    def models(self):
        req = urllib.request.Request(self.base_url + "/models",
                                     headers={"Authorization": f"Bearer {self.api_key}"} if self.api_key else {})
        try:
            with OPENER.open(req, timeout=30) as r:
                data = json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            raise BackendError(f"LLM endpoint returned HTTP {e.code} for /models: "
                               f"{e.read().decode('utf-8', 'replace')[:400]}")
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            px = proxy_for(self.base_url)
            hint = f" (sent through proxy {px}; try --no-proxy)" if px else ""
            raise BackendError(f"cannot reach {self.base_url}/models: {getattr(e, 'reason', e)}{hint}")
        return sorted(m.get("id", "") for m in data.get("data", []) if isinstance(m, dict))

    def __init__(self, base_url, model, api_key, timeout, json_mode):
        self.base_url, self.model, self.api_key = base_url.rstrip("/"), model, api_key
        self.timeout, self.json_mode = timeout, json_mode

    def complete(self, prompt, max_tokens):
        payload = {"model": self.model, "messages": [{"role": "user", "content": prompt}],
                   "temperature": 0.2, "max_tokens": max_tokens}
        if self.json_mode:
            payload["response_format"] = {"type": "json_object"}
        headers = {"Authorization": f"Bearer {self.api_key}"} if self.api_key else {}
        r = _post_json(self.base_url + "/chat/completions", payload, headers, self.timeout)
        try:
            return r["choices"][0]["message"]["content"] or ""
        except (KeyError, IndexError, TypeError):
            raise BackendError(f"unexpected response shape: {str(r)[:400]}")


class AnthropicBackend:
    name = "anthropic"

    def __init__(self, base_url, model, api_key, timeout):
        self.base_url = (base_url or "https://api.anthropic.com").rstrip("/")
        self.model, self.api_key, self.timeout = model, api_key, timeout

    def complete(self, prompt, max_tokens):
        payload = {"model": self.model, "max_tokens": max_tokens,
                   "messages": [{"role": "user", "content": prompt}]}
        headers = {"x-api-key": self.api_key or "", "anthropic-version": "2023-06-01"}
        r = _post_json(self.base_url + "/v1/messages", payload, headers, self.timeout)
        try:
            return "".join(b.get("text", "") for b in r["content"] if b.get("type") == "text")
        except (KeyError, TypeError):
            raise BackendError(f"unexpected response shape: {str(r)[:400]}")


class MockBackend:
    """Deterministic answers built from simple patterns, so the UI can be tried without an LLM."""
    name = "mock"
    model = "mock"

    def complete(self, prompt, max_tokens):
        mode = prompt.split("\n", 1)[0]
        if mode == "MODE: correct":
            para = prompt.rsplit("=== PARAGRAPH ===\n", 1)[1].strip()
            return json.dumps(self._correct(para), ensure_ascii=False)
        if mode == "MODE: repair":
            orig = prompt.split("=== ORIGINAL ===\n", 1)[1].split("\n\n=== YOUR REVISION ===", 1)[0]
            return json.dumps({"revision": orig.strip(), "hedge_notes": "mock: original restored"})
        if mode == "MODE: annotate":
            body = prompt.rsplit("=== PARAGRAPHS ===\n", 1)[1]
            out = []
            for m in re.finditer(r"\[(p\d+)\]\n(.*?)(?=\n\n\[p\d+\]\n|\Z)", body, re.S):
                out.append({"id": m.group(1), "point": "(mock) 요점 추출은 LLM 연결 후 표시됩니다.",
                            "annotations": self._marks(m.group(2))})
            return json.dumps({"paragraphs": out}, ensure_ascii=False)
        return "{}"

    PATTERNS = [
        (r"\b(?:The|the) \w+(?:tion|ment) of [^,.]{3,60}?(?= was| were| is| are)", "S2", "high",
         "행위가 명사(nominalization)에 묻혀 있고 동사가 비어 있음.", "행위자를 주어로, 행위를 동사로"),
        (r"\b(?:was|were) (?:performed|carried out|conducted|observed|obtained)\b", "S2", "medium",
         "빈 동사(empty verb). 실제 행위가 앞의 명사에 있음.", "명사를 동사로 되돌리기"),
        (r"(?:^|(?<=[.] ))(?:Also|In addition|Moreover|Furthermore),", "P1", "medium",
         "접속어로만 이어짐. 앞 문장의 stress와 이 문장의 topic이 연결되지 않음.", "앞 문장 끝의 내용을 topic으로"),
        (r"It is (?:considered|believed|thought) that", "S1", "medium",
         "판단의 주체가 숨겨짐.", "누가 그렇게 보는지 주어로 (hedge 유지)"),
        (r"[^.]*, respectively\.", "S5", "low",
         "문장 끝(stress position)이 'respectively'라 값의 대응을 거꾸로 맞춰야 함.", "값과 대상을 짝지어 나란히"),
    ]

    def _marks(self, para):
        out = []
        for pat, p, sev, comment, hint in self.PATTERNS:
            for m in re.finditer(pat, para):
                out.append({"quote": m.group(0).strip(), "principle": p, "severity": sev,
                            "comment": comment, "hint": hint})
        return out[:5]

    def _correct(self, para):
        sents = [s for s in re.split(r"(?<=[.!?])\s+", para) if s]
        smap = []
        for i, s in enumerate(sents, 1):
            w = s.split()
            smap.append({"n": i, "topic": " ".join(w[:4]), "old_new": "new" if i == 1 else "old",
                         "verb": "?", "action_in_verb": "?", "subject_words": None, "stress": " ".join(w[-3:])})
        findings = [{"principle": m["principle"], "quote": m["quote"], "problem": m["comment"]}
                    for m in self._marks(para)]
        rev = re.sub(r"(?:^|(?<=[.] ))(?:Also|In addition|Moreover|Furthermore), (\w)",
                     lambda m: m.group(1).upper(), para)
        return {"point": "(mock) LLM을 연결하면 요점이 여기에 표시됩니다.", "sentence_map": smap,
                "findings": findings, "revision": rev,
                "changes": [{"principle": "P1", "what": "(mock) 문두 접속어 제거만 수행"}],
                "hedge_notes": "none", "caveats": ["mock backend: 실제 교정이 아닙니다."], "grammar": []}


# ---------------------------------------------------------------------------
# Uploads
# ---------------------------------------------------------------------------
def extract_text(name, data):
    ext = name.lower().rsplit(".", 1)[-1] if "." in name else ""
    if ext == "pdf":
        try:
            from pypdf import PdfReader
        except ImportError:
            raise ValueError("PDF needs pypdf on the server (pip install pypdf), or paste the text")
        reader = PdfReader(io.BytesIO(data))
        pages = [(p.extract_text() or "") for p in reader.pages]
        return pdf_to_paragraphs("\n".join(pages))
    if ext == "docx":
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            xml = z.read("word/document.xml").decode("utf-8")
        paras = []
        for p in re.findall(r"<w:p[ >].*?</w:p>", xml, re.S):
            t = "".join(re.findall(r"<w:t(?: [^>]*)?>([^<]*)</w:t>", p))
            paras.append(unescape_xml(t))
        return "\n\n".join(x for x in paras if x.strip())
    return data.decode("utf-8", "replace")


def unescape_xml(s):
    return (s.replace("&lt;", "<").replace("&gt;", ">").replace("&quot;", '"')
            .replace("&apos;", "'").replace("&amp;", "&"))


def pdf_to_paragraphs(text):
    """PDF text comes as hard-wrapped lines. Rejoin lines into paragraphs: a line ending in
    sentence punctuation and noticeably shorter than the column starts a new paragraph."""
    lines = [l.rstrip() for l in text.splitlines()]
    widths = sorted(len(l) for l in lines if l.strip())
    col = widths[int(len(widths) * 0.8)] if widths else 80
    out, cur = [], ""
    for l in lines:
        s = l.strip()
        if not s:
            if cur:
                out.append(cur); cur = ""
            continue
        if cur.endswith("-") and s[:1].islower():
            cur = cur[:-1] + s
        else:
            cur = (cur + " " + s).strip()
        if re.search(r"[.?!:]$", s) and len(s) < 0.7 * col:
            out.append(cur); cur = ""
    if cur:
        out.append(cur)
    return "\n\n".join(out)


# ---------------------------------------------------------------------------
# HTTP
# ---------------------------------------------------------------------------
class Handler(BaseHTTPRequestHandler):
    backend = None
    page = None
    allow_page_llm = False
    timeout = 300.0
    json_mode = False

    def log_message(self, fmt, *args):
        sys.stderr.write("[%s] %s\n" % (self.log_date_time_string(), fmt % args))

    def _send(self, code, body, ctype="application/json; charset=utf-8"):
        if isinstance(body, (dict, list)):
            body = json.dumps(body, ensure_ascii=False)
        data = body.encode("utf-8") if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def _body(self):
        n = int(self.headers.get("Content-Length") or 0)
        if n > MAX_UPLOAD:
            raise ValueError("upload too large")
        return self.rfile.read(n)

    def do_GET(self):
        if self.path in ("/", "/index.html"):
            page = Handler.page or render_page(backend_info())
            return self._send(200, page, "text/html; charset=utf-8")
        if self.path == "/api/config":
            return self._send(200, self.info())
        self._send(404, {"error": "not found"})

    def info(self):
        return backend_info()

    def page_backend(self, req, need_model=True):
        """The endpoint typed into the page's settings, if this server allows that."""
        llm = req.get("llm")
        if not llm:
            return self.backend
        if not Handler.allow_page_llm:
            raise ValueError("this server does not take an LLM endpoint from the page; "
                             "start it with --allow-page-llm, or set --base-url/--model on the server")
        base, model = (llm.get("base_url") or "").strip(), (llm.get("model") or "").strip()
        if not re.match(r"^https?://", base):
            raise ValueError("the base URL in the page settings must start with http:// or https://")
        if need_model and not model:
            raise ValueError("choose a model in the page settings")
        return OpenAIBackend(base, model, (llm.get("api_key") or "").strip(), Handler.timeout, Handler.json_mode)

    def do_POST(self):
        try:
            if self.path == "/api/complete":
                req = json.loads(self._body() or b"{}")
                prompt = req.get("prompt") or ""
                if not prompt:
                    return self._send(400, {"error": "missing prompt"})
                max_tokens = max(256, min(int(req.get("max_tokens") or 4096), 16000))
                text = self.page_backend(req).complete(prompt, max_tokens)
                return self._send(200, {"text": text})
            if self.path == "/api/models":
                req = json.loads(self._body() or b"{}")
                be = self.page_backend(req, need_model=False)
                if not isinstance(be, OpenAIBackend):
                    return self._send(200, {"models": [getattr(be, "model", "")]})
                return self._send(200, {"models": be.models()})
            if self.path == "/api/extract":
                name = self.headers.get("X-Filename") or "upload.txt"
                return self._send(200, {"text": extract_text(name, self._body())})
            self._send(404, {"error": "not found"})
        except BackendError as e:
            self._send(502, {"error": str(e)})
        except (ValueError, KeyError, zipfile.BadZipFile) as e:
            self._send(400, {"error": str(e)})
        except Exception as e:  # keep the server up; report to the page
            self._send(500, {"error": f"{type(e).__name__}: {e}"})


def backend_info():
    b = Handler.backend
    return {"kind": "server", "backend": b.name, "model": getattr(b, "model", ""),
            "allow_page_llm": Handler.allow_page_llm}


def make_backend(args):
    if args.backend == "mock":
        return MockBackend()
    if args.backend == "openai":
        key = os.environ.get("SS_API_KEY") or os.environ.get("OPENAI_API_KEY") or ""
        if not args.model:
            sys.exit("--model is required for --backend openai")
        return OpenAIBackend(args.base_url or "https://api.openai.com/v1", args.model, key,
                             args.timeout, args.json_mode)
    if args.backend == "anthropic":
        key = os.environ.get("SS_API_KEY") or os.environ.get("ANTHROPIC_API_KEY") or ""
        if not key:
            sys.exit("set ANTHROPIC_API_KEY (or SS_API_KEY) for --backend anthropic")
        return AnthropicBackend(args.base_url, args.model or "claude-sonnet-5-5", key, args.timeout)
    sys.exit(f"unknown backend {args.backend}")


def main(argv=None):
    p = argparse.ArgumentParser(description="scientific-style writing UI server")
    p.add_argument("--backend", default=os.environ.get("SS_BACKEND", "mock"),
                   choices=["openai", "anthropic", "mock"])
    p.add_argument("--base-url", default=os.environ.get("SS_BASE_URL"))
    p.add_argument("--model", default=os.environ.get("SS_MODEL"))
    p.add_argument("--host", default=os.environ.get("SS_HOST", "127.0.0.1"))
    p.add_argument("--port", type=int, default=int(os.environ.get("SS_PORT", "8765")))
    p.add_argument("--timeout", type=float, default=300.0, help="seconds per LLM call")
    p.add_argument("--json-mode", action="store_true",
                   help="send response_format=json_object (only if your endpoint supports it)")
    p.add_argument("--allow-page-llm", action="store_true",
                   help="let the page's settings choose the OpenAI-compatible endpoint, model and key "
                        "(on by default when serving 127.0.0.1 only)")
    p.add_argument("--no-proxy", action="store_true",
                   help="ignore HTTP(S)_PROXY for LLM calls (for an endpoint on the internal network)")
    p.add_argument("--dev", action="store_true", help="re-read index.html/core.js on every request")
    args = p.parse_args(argv)
    global OPENER, OPENER_PROXY_OFF
    if args.no_proxy:
        OPENER, OPENER_PROXY_OFF = urllib.request.build_opener(urllib.request.ProxyHandler({})), True
    Handler.backend = make_backend(args)
    Handler.timeout, Handler.json_mode = args.timeout, args.json_mode
    Handler.allow_page_llm = args.allow_page_llm or args.host in ("127.0.0.1", "localhost", "::1")
    if not args.dev:
        Handler.page = render_page(backend_info())
    srv = ThreadingHTTPServer((args.host, args.port), Handler)
    print(f"scientific-style UI on http://{args.host}:{args.port}  (backend: {Handler.backend.name}, "
          f"model: {getattr(Handler.backend, 'model', '')})", flush=True)
    base = getattr(Handler.backend, "base_url", None)
    if base:
        px = proxy_for(base)
        print(f"LLM endpoint {base}" + (f" via proxy {px} (use --no-proxy if it is internal)" if px else " (no proxy)"),
              flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
