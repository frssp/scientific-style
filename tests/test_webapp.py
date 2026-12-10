"""Tests for webapp/: JS core vs preserve_check.py parity, server with the mock backend, uploads.
Run: python3 -m pytest tests   (the JS tests are skipped when node is not installed)"""
import io
import json
import shutil
import subprocess
import sys
import threading
import urllib.error
import urllib.request
import zipfile
from http.server import ThreadingHTTPServer
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "webapp"))
sys.path.insert(0, str(ROOT / "skills/scientific-style/scripts"))
import preserve_check  # noqa: E402
import server  # noqa: E402

NODE = shutil.which("node")
CASES = [
    ("The growth per cycle was 0.45 Å/cycle at 250 °C [12], which suggests rutile TiO2.",
     "TiO2 grew at 0.45 Å/cycle at 250 °C [12]; this suggests rutile."),
    ("The film was 12 nm thick (Kim et al., 2021).", "The film was 13 nm thick."),
    ("Leakage was 3.2 × 10^-7 A/cm2 on S-03 and E_g = 3.1 eV \\cite{lee2020}.",
     "On S-03, leakage was 3.2 × 10^-7 A/cm2 and E_g = 3.1 eV \\cite{lee2020}."),
    ("It is shown that HfO2 may crystallize.", "HfO2 likely crystallizes."),
    ((ROOT / "skills/scientific-style/examples/tio2_before.txt").read_text(encoding="utf-8"),
     (ROOT / "skills/scientific-style/examples/tio2_after.txt").read_text(encoding="utf-8")),
]


def node(script, *args):
    r = subprocess.run([NODE, "-e", script, *args], capture_output=True, text=True, cwd=ROOT, check=True)
    return json.loads(r.stdout)


@pytest.mark.skipif(not NODE, reason="node not installed")
def test_js_preserve_check_matches_python():
    js = node("""const c=require('./webapp/core.js');const cases=JSON.parse(process.argv[1]);
      console.log(JSON.stringify(cases.map(([a,b])=>{const d=c.preserveCheck(a,b).differences;
        for(const k in d) d[k]=d[k].map(({item,before,after})=>({item,before,after})); return d;})))""",
              json.dumps(CASES))
    py = [preserve_check.diff(preserve_check.extract(a), preserve_check.extract(b)) for a, b in CASES]
    assert js == py


@pytest.mark.skipif(not NODE, reason="node not installed")
def test_js_helpers():
    out = node("""const c=require('./webapp/core.js');
      const t='Rutile forms on RuO2 [3]. Also, the  film is thin.';
      const r={
        loc:c.locateQuote(t,'Also, the film is thin.'),
        miss:c.locateQuote(t,'not in text'),
        diff:c.diffWords('a b c d e','a x c d e').map(o=>o.type),
        json:c.parseJSON('Here:\\n```json\\n{"a":[1,2,],}\\n```'),
        blocks:c.splitDocument('Introduction\\n\\n'+'word '.repeat(20)+'.\\n\\nFigure 1. A caption that is long enough to be skipped here.\\n\\nReferences\\n\\n[1] '+'ref '.repeat(20)).map(b=>b.kind),
        rules:c.ruleMarks('This shows a novel result. Values were 1 and 2, respectively.').map(m=>m.principle),
        latex:c.cleanLatex('\\\\documentclass{x}\\\\begin{document}\\\\section{Intro}Text % comment\\n\\\\end{document}')};
      console.log(JSON.stringify(r))""")
    assert out["loc"] == {"start": 26, "end": 50}
    assert out["miss"] is None
    assert out["diff"] == ["eq", "del", "ins", "eq"]
    assert out["json"] == {"a": [1, 2]}
    assert out["blocks"] == ["heading", "para", "skip", "heading", "skip"]
    assert sorted(out["rules"]) == ["C", "S5", "S7"]
    assert "# Intro" in out["latex"] and "comment" not in out["latex"]


@pytest.fixture()
def live():
    server.Handler.backend = server.MockBackend()
    server.Handler.page = None
    srv = ThreadingHTTPServer(("127.0.0.1", 0), server.Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_address[1]}"
    srv.shutdown()


def post(url, body, headers=None):
    req = urllib.request.Request(url, data=body, headers=headers or {}, method="POST")
    with urllib.request.urlopen(req) as r:
        return json.loads(r.read())


def test_page_is_self_contained(live):
    html = urllib.request.urlopen(live + "/").read().decode("utf-8")
    assert "__SKILL_BUNDLE__" not in html and "__DEMO__" not in html
    assert 'src="core.js"' not in html and "SSCore" in html
    assert "Characters as subjects" in html  # SKILL.md text inlined


@pytest.mark.parametrize("mode,key", [("correct", "revision"), ("annotate", "paragraphs")])
def test_complete_with_mock(live, mode, key):
    tail = ("=== PARAGRAPH ===\nAlso, the film was thin. The deposition was performed at 250 °C."
            if mode == "correct" else "=== PARAGRAPHS ===\n[p1]\nAlso, the film was thin.")
    r = post(live + "/api/complete", json.dumps({"prompt": f"MODE: {mode}\n...\n{tail}"}).encode())
    assert key in json.loads(r["text"])


def test_extract_docx(live):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("word/document.xml", '<w:document xmlns:w="x"><w:body><w:p><w:r><w:t>TiO2 &amp; RuO2</w:t></w:r></w:p>'
                   '<w:p><w:r><w:t xml:space="preserve">Second </w:t></w:r><w:r><w:t>para.</w:t></w:r></w:p></w:body></w:document>')
    r = post(live + "/api/extract", buf.getvalue(), {"X-Filename": "paper.docx"})
    assert r["text"] == "TiO2 & RuO2\n\nSecond para."


def test_pdf_lines_rejoined():
    text = ("The films were grown by ALD at 250 °C on Ru and RuO2 bottom elec-\n"
            "trodes, and XRD showed rutile on RuO2 only and anatase on the Ru films.\n"
            "This is short.\n"
            "A new paragraph starts here and runs to the full column width of the page.\n")
    out = server.pdf_to_paragraphs(text)
    assert "electrodes" in out and out.count("\n\n") == 1


@pytest.fixture()
def fake_openai():
    """A stand-in OpenAI-compatible endpoint: /models and /chat/completions."""
    from http.server import BaseHTTPRequestHandler

    class H(BaseHTTPRequestHandler):
        def _json(self, obj, code=200):
            d = json.dumps(obj).encode()
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(d)))
            self.end_headers()
            self.wfile.write(d)

        def do_GET(self):
            self._json({"data": [{"id": "inhouse-8b"}]})

        def do_POST(self):
            req = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            self._json({"choices": [{"message": {"content": "model=" + req["model"]}}]})

        def log_message(self, *a):
            pass

    srv = ThreadingHTTPServer(("127.0.0.1", 0), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{srv.server_address[1]}/v1"
    srv.shutdown()


def test_page_llm_settings_route_through_server(live, fake_openai):
    server.Handler.allow_page_llm = True
    llm = {"base_url": fake_openai, "model": "inhouse-8b", "api_key": "k"}
    assert post(live + "/api/models", json.dumps({"llm": llm}).encode())["models"] == ["inhouse-8b"]
    r = post(live + "/api/complete", json.dumps({"prompt": "x", "llm": llm}).encode())
    assert r["text"] == "model=inhouse-8b"


def test_page_llm_refused_when_not_allowed(live, fake_openai):
    server.Handler.allow_page_llm = False
    body = json.dumps({"prompt": "x", "llm": {"base_url": fake_openai, "model": "m"}}).encode()
    with pytest.raises(urllib.error.HTTPError) as e:
        post(live + "/api/complete", body)
    assert e.value.code == 400
