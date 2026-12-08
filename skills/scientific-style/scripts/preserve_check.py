#!/usr/bin/env python3
"""Compare two versions of a scientific passage for content a style edit must keep.

Lists numbers (with units), citation markers, chemical formulas / sample IDs,
and hedge words that appear a different number of times in BEFORE and AFTER.
Exit code 0 if nothing differs, 1 if something does, 2 on bad input.

    python3 preserve_check.py before.txt after.txt [--json]

A clean result does not prove the meaning is preserved: it cannot see a claim
that was reordered into a different meaning, or an observation turned into an
interpretation. Read both versions side by side as well.
"""
import argparse
import json
import re
import sys
from collections import Counter

UNIT = (
    r"(?:\s?(?:%|°C|K|eV|meV|nm|µm|um|mm|cm|Å|A/cycle|Å/cycle|nm/cycle|s|ms|min|h|"
    r"Pa|mPa|Torr|mTorr|sccm|V|mV|MV/cm|A/cm2|A/cm²|F|fF|µF|Ω|ohm|J|mJ|W|"
    r"g/cm3|g/cm³|at\.%|wt\.%|cycles?))?"
)
# A number with optional sign, ± part and unit; ranges like 200–300 °C are caught as two numbers.
NUMBER = re.compile(
    r"(?<![\w.])[-−~≈<>≤≥]?\d+(?:[.,]\d+)?(?:\s?(?:±|\+/-)\s?\d+(?:\.\d+)?)?" + UNIT + r"(?![\w])"
)
CITATION = re.compile(
    r"\\cite[pt]?\*?\{[^}]*\}"            # LaTeX
    r"|\[\d+(?:\s*[-–,]\s*\d+)*\]"       # [12], [3-5], [1, 4]
    r"|\([A-Z][A-Za-z\-]+(?: et al\.)?(?: and [A-Z][A-Za-z\-]+)?,? \d{4}[a-z]?\)"  # (Kim et al., 2021)
)
# Tokens with an uppercase letter followed by a digit or another uppercase run:
# TiO2, RuO2, Al2O3, HfO2, TDMAT, S-03, E_g. Keeps common sentence-initial words out.
FORMULA = re.compile(r"\b(?:[A-Z][a-z]?\d*){2,}\b|\b[A-Z][a-z]?\d+\b|\b[A-Z]+-\d+\b|\b[A-Za-z]+_[A-Za-z0-9]+\b")
HEDGES = [
    "demonstrate", "demonstrates", "demonstrated", "prove", "proves", "proved",
    "show", "shows", "showed", "shown", "confirm", "confirms", "confirmed",
    "indicate", "indicates", "indicated", "suggest", "suggests", "suggested",
    "imply", "implies", "implied", "consistent with", "may", "might", "could",
    "likely", "unlikely", "possibly", "possible", "probably", "presumably",
    "considered", "believed", "expected", "assumed", "proposed",
    "appear", "appears", "appeared", "seem", "seems", "approximately", "about",
    "roughly", "partially", "partly", "largely", "mainly", "clearly", "evidently",
    "significantly", "not", "no",
]
HEDGE = re.compile(r"\b(" + "|".join(re.escape(h) for h in sorted(HEDGES, key=len, reverse=True)) + r")\b", re.I)


def norm_space(s):
    return re.sub(r"\s+", " ", s.replace("−", "-").replace("+/-", "±")).strip()


def extract(text):
    cites = Counter(norm_space(m.group(0)) for m in CITATION.finditer(text))
    # Remove citations first so [14] or (Kim, 2021) are not also counted as numbers or IDs.
    stripped = CITATION.sub(" ", text)
    numbers = Counter(norm_space(m.group(0)) for m in NUMBER.finditer(stripped))
    formulas = Counter(m.group(0) for m in FORMULA.finditer(stripped)
                       if any(c.isdigit() for c in m.group(0)) or sum(c.isupper() for c in m.group(0)) >= 2)
    hedges = Counter(m.group(1).lower() for m in HEDGE.finditer(text))
    return {"numbers": numbers, "citations": cites, "formulas_ids": formulas, "hedges": hedges}


def diff(a, b):
    out = {}
    for kind in a:
        rows = []
        for key in sorted(set(a[kind]) | set(b[kind])):
            if a[kind][key] != b[kind][key]:
                rows.append({"item": key, "before": a[kind][key], "after": b[kind][key]})
        out[kind] = rows
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("before")
    p.add_argument("after")
    p.add_argument("--json", action="store_true")
    args = p.parse_args(argv)
    try:
        with open(args.before, encoding="utf-8") as f:
            before = f.read()
        with open(args.after, encoding="utf-8") as f:
            after = f.read()
    except OSError as e:
        print(f"cannot read input: {e}", file=sys.stderr)
        return 2
    d = diff(extract(before), extract(after))
    changed = any(d.values())
    if args.json:
        print(json.dumps({"changed": changed, "differences": d}, ensure_ascii=False, indent=2))
    else:
        if not changed:
            print("preserve_check: no differences in numbers, citations, formulas/IDs or hedge words.")
        for kind, rows in d.items():
            for r in rows:
                print(f"[{kind}] {r['item']!r}: before {r['before']}, after {r['after']}")
        if changed:
            print("Hedge-word counts can change legitimately (a deleted 'It was shown that' frame); "
                  "check each against the hedge ladder in SKILL.md.")
    return 1 if changed else 0


if __name__ == "__main__":
    sys.exit(main())
