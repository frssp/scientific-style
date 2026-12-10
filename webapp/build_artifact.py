#!/usr/bin/env python3
"""Build one self-contained HTML file (skill text, core.js and examples inlined).

The file works as a claude.ai artifact page, where it calls Claude through the page's
`sample` capability. Opened from disk it shows the examples only (no LLM).

    python3 webapp/build_artifact.py [out.html]      # default: webapp/dist/scientific-style.html
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from server import render_page  # noqa: E402

out = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / "dist" / "scientific-style.html"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(render_page({"kind": "artifact"}), encoding="utf-8")
print(f"wrote {out} ({out.stat().st_size // 1024} KB)")
