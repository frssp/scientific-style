# scientific-style

A Claude Code skill that diagnoses and revises English scientific prose (papers, reports, research notes; tuned for materials science) for clarity. It applies reader-expectation principles from Joseph M. Williams, *Style: Lessons in Clarity and Grace*, and George Gopen and Judith Swan, "The Science of Scientific Writing", *American Scientist* 78 (1990), and it does not change numbers, citations, claims or hedge strength.

The skill works one paragraph at a time. It shows a diagnosis before the revision, so the author can learn each move and reject any edit, and it runs a preservation check that compares numbers with units, citation markers, chemical formulas and sample IDs, and hedge words between the two versions.

## Contents

```
.claude-plugin/          plugin.json and marketplace.json, so the repo installs as a plugin
skills/scientific-style/
  SKILL.md               the skill: what must not change, diagnosis lenses, procedure, report format
  references/
    korean-authors.md    patterns common in English written by Korean speakers
    journal-guidance.md  what Nature, Springer Nature, ACS, RSC, AIP and Wiley editors ask for
  scripts/
    preserve_check.py    before/after check for numbers, citations, formulas, hedges (stdlib only)
  examples/              TiO2 before/after paragraph and the full report
webapp/                  browser UI: revise a paragraph, or annotate a whole paper (see webapp/README.md)
tests/                   pytest tests for preserve_check.py and the web UI
```

## Install

As a plugin, from inside Claude Code:

```
/plugin marketplace add frssp/scientific-style
/plugin install scientific-style@scientific-style
```

While the repository is private, the machine needs git access to it (for example `gh auth login` or an SSH key). A local clone works too: `/plugin marketplace add /path/to/scientific-style`.

As a plain skill, copy the skill directory into your personal or project skills folder:

```bash
git clone https://github.com/frssp/scientific-style.git
cp -r scientific-style/skills/scientific-style ~/.claude/skills/        # all projects
# or: cp -r scientific-style/skills/scientific-style <project>/.claude/skills/
```

The skill also works in claude.ai: zip `skills/scientific-style/` and upload it under Settings > Capabilities > Skills.

## Usage

Ask Claude to edit, tighten, clarify or review a paragraph or section, or to explain why a passage is hard to read; the skill triggers from its description. For example, "Tighten this results paragraph and tell me what you changed", or "I am a Korean author submitting to Chem. Mater.; review the abstract".

The preservation check runs on its own as well:

```bash
python3 skills/scientific-style/scripts/preserve_check.py before.txt after.txt          # exit 0 clean, 1 differs, 2 bad input
python3 skills/scientific-style/scripts/preserve_check.py before.txt after.txt --json
```

A clean result does not prove the meaning is preserved: the script cannot see a claim reordered into a different meaning, or an observation turned into an interpretation. Read both versions side by side as well.

## Writing UI

`webapp/` holds a browser page with two modes: paste a paragraph to get the diagnosis, a before/after diff and the preservation check; or upload a paper to get inline annotations by principle without rewriting. It runs against any OpenAI-compatible endpoint (for an in-house LLM), the Anthropic API, or Claude inside claude.ai:

```bash
python3 webapp/server.py --backend openai --base-url http://llm.internal:8000/v1 --model <model>
```

See [webapp/README.md](webapp/README.md).

## Status and limits

The worked TiO2 example was produced by hand by the author, not by an independent test. There is no evidence yet that the skill improves output over a one-line "edit for clarity" prompt. The principles are well-tested craft, not measured law; none has been shown in controlled reading experiments to speed comprehension of scientific text.

## Tests

```bash
python3 -m pytest tests
```

## Related work and attribution

Two public skills cover nearby ground, both MIT-licensed: `reader-expectations-prose` in [quarto-dev/q2](https://github.com/quarto-dev/q2) applies Gopen & Swan at sentence level, and `argumentative-flow` in [seandavi/scriptorium](https://github.com/seandavi/scriptorium) restructures a manuscript section with strict preservation rules. This skill was written independently and copies no code or text from either; it adds Williams' character/action and paragraph principles, the preservation script, journal guidance and notes for Korean authors. The writing principles belong to their authors, cited above; the journal guidance summarizes public author instructions with sources listed in `references/journal-guidance.md`.

## License

MIT, see [LICENSE](LICENSE).
