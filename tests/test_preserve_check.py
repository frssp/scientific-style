"""Tests for skills/scientific-style/scripts/preserve_check.py. Run: python3 -m pytest tests"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/scientific-style/scripts/preserve_check.py"
EXAMPLES = ROOT / "skills/scientific-style/examples"


def run(tmp_path, before, after, *extra):
    b, a = tmp_path / "b.txt", tmp_path / "a.txt"
    b.write_text(before, encoding="utf-8")
    a.write_text(after, encoding="utf-8")
    return subprocess.run([sys.executable, str(SCRIPT), str(b), str(a), *extra],
                          capture_output=True, text=True)


def test_identical_text_is_clean(tmp_path):
    text = "The growth per cycle was 0.45 Å/cycle at 250 °C [12], which suggests rutile TiO2."
    assert run(tmp_path, text, text).returncode == 0


def test_reordered_sentence_with_same_content_is_clean(tmp_path):
    before = "At 250 °C, a growth per cycle of 0.45 Å/cycle was measured for TiO2 [12]."
    after = "TiO2 grew at 0.45 Å/cycle at 250 °C [12]."
    assert run(tmp_path, before, after).returncode == 0


def test_changed_number_is_flagged(tmp_path):
    r = run(tmp_path, "The film was 12 nm thick.", "The film was 13 nm thick.")
    assert r.returncode == 1
    assert "12" in r.stdout and "13" in r.stdout


def test_dropped_citation_is_flagged(tmp_path):
    r = run(tmp_path, "Rutile forms on RuO2 [3].", "Rutile forms on RuO2.")
    assert r.returncode == 1


def test_hedge_change_is_flagged(tmp_path):
    r = run(tmp_path, "The shift suggests lattice expansion.", "The shift demonstrates lattice expansion.")
    assert r.returncode == 1


def test_json_output_parses(tmp_path):
    r = run(tmp_path, "12 nm", "13 nm", "--json")
    json.loads(r.stdout)


def test_missing_file_is_bad_input(tmp_path):
    r = subprocess.run([sys.executable, str(SCRIPT), str(tmp_path / "nope.txt"), str(tmp_path / "nope2.txt")],
                       capture_output=True, text=True)
    assert r.returncode == 2


def test_bundled_example_reports_known_differences():
    r = subprocess.run([sys.executable, str(SCRIPT), str(EXAMPLES / "tio2_before.txt"),
                        str(EXAMPLES / "tio2_after.txt")], capture_output=True, text=True)
    assert r.returncode == 1
    assert "RuO2" in r.stdout
