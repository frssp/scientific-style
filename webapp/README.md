# Writing UI

A browser page on top of the scientific-style skill, with two modes.

**교정 (Revise).** Paste one or more English paragraphs. Each paragraph gets the skill's report: the point as the model reads it, findings tagged by principle (S1–S7, P1–P7, Concision) and quoted from the text, a revision shown as a before/after diff, side by side, or clean, what changed, caveats, a sentence map, and grammar listed separately. After every answer the page runs the preservation check (a JavaScript port of `scripts/preserve_check.py`, tested against it). If a number, citation, or formula/ID changed, the page asks the model once to restore it, and shows what remains. Hedge-word and formula-count changes are shown as "확인 필요" with the model's explanation, since a deleted "It was shown that" frame changes counts without changing strength.

**어노테이션 (Annotate).** Upload `.txt`, `.md`, `.tex`, `.docx` (and `.pdf` when run through `server.py`) or paste a paper. The page splits it into paragraphs, skips headings, captions and the reference list, and asks the model for annotations only, never a rewrite: an exact quote, a principle, a severity, what goes wrong for the reader, and the direction of a fix. Quotes are highlighted in place by string match; a quote the page cannot find is listed, not guessed. Each paragraph also gets the model's one-line reading of its point, so a missing or buried point (P2) is visible at a glance. A tally by principle filters the marks; deterministic rule marks (empty openers, hype words, stacked hedges, "respectively." endings, bare "This") can be shown alongside and are labelled as rules. "이 단락 교정 →" sends a paragraph to Revise. Results copy out as Markdown or JSON.

The prompts include `SKILL.md` and, optionally, `references/korean-authors.md` and `references/journal-guidance.md`, read from the skill directory when the page is built, so the page and the Claude Code skill follow the same rules.

## 사내 OpenAI-compatible API로 쓰기 (빠른 시작)

Python 3.9+만 있으면 됩니다 (추가 패키지 없음, PDF 업로드만 `pip install pypdf`).

```bash
git clone https://github.com/frssp/scientific-style.git
cd scientific-style
python3 webapp/server.py            # http://127.0.0.1:8765 를 브라우저로 엽니다
```

페이지 오른쪽 위 **설정 → 사내 LLM**에서 Base URL(`http://<사내 주소>/v1`처럼 `/v1`까지), API key를 넣고 **연결 테스트**를 누르면 model 목록을 불러오고 짧은 응답까지 확인합니다. model을 고르고 "이 endpoint로 교정·어노테이션"을 켜면 됩니다. 요청은 server.py가 대신 보내므로 브라우저 CORS 문제가 없고, key는 "저장"을 켜지 않으면 브라우저에 남지 않습니다.

회사 PC에 `HTTP_PROXY`/`HTTPS_PROXY`가 설정되어 있으면 사내 주소 요청까지 proxy로 가서 "cannot reach … via proxy" 오류가 날 수 있습니다. 그때는 `python3 webapp/server.py --no-proxy`로 실행하거나 사내 host를 `NO_PROXY`에 넣으세요.

팀이 함께 쓰는 서버로 띄울 때는 endpoint를 서버에 고정하는 편이 안전합니다 (페이지 설정은 127.0.0.1로 띄울 때만 기본 허용, 그 외에는 `--allow-page-llm`):

```bash
SS_API_KEY=... python3 webapp/server.py --host 0.0.0.0 --backend openai \
    --base-url http://llm.internal:8000/v1 --model <model> --no-proxy
```

claude.ai에 올린 페이지는 보안 정책상 사내 주소로 요청을 보낼 수 없어서 Claude만 씁니다. `build_artifact.py`로 만든 HTML 파일을 PC에서 직접 열면 브라우저가 endpoint를 바로 부르는데, 이 경우 endpoint가 CORS를 허용해야 합니다.

## Run it

With an in-house or any OpenAI-compatible endpoint (vLLM, Ollama, LiteLLM, OpenAI):

```bash
SS_API_KEY=... python3 webapp/server.py --backend openai --base-url http://llm.internal:8000/v1 --model <model>
```

With the Anthropic API:

```bash
ANTHROPIC_API_KEY=... python3 webapp/server.py --backend anthropic --model claude-sonnet-5-5
```

Without an LLM, to try the interface (canned answers):

```bash
python3 webapp/server.py --backend mock
```

Open http://127.0.0.1:8765. The server uses only the Python standard library; `pypdf` is needed for PDF uploads. `--host 0.0.0.0` serves a team, but there is no login, so put it behind the usual reverse proxy or SSO. API keys stay on the server. Add `--json-mode` if the endpoint supports `response_format: json_object`, which makes small models return valid JSON more often.

As a claude.ai artifact, which calls Claude through the page's `sample` capability:

```bash
python3 webapp/build_artifact.py        # writes webapp/dist/scientific-style.html
```

## Files

```
index.html         the page (no build step, no external JS)
core.js            pure functions: preservation check port, diff, paragraph split, quote location, prompts, rule marks
server.py          serves the page, forwards prompts to the LLM backend, extracts text from PDF/DOCX
build_artifact.py  writes one self-contained HTML file
demo.json          example paragraph and example annotated manuscript shown at first load (made up, marked as examples)
```

## Limits

The preservation check compares counts of numbers, citation markers, formulas/IDs and hedge words. It cannot see a claim reordered into a different meaning, or an interpretation folded into an observation; read the side-by-side view for that. Annotation quality depends on the model: a small in-house model will miss paragraph-level problems (P1, P2, P5) more often than sentence-level ones. PDF text from two-column layouts may come out with broken paragraphs; `.docx` or `.tex` give cleaner input. Long papers are sent in batches of up to six paragraphs, three batches at a time.
