---
name: scientific-style
description: Diagnose and revise English scientific prose (papers, reports, research notes in materials science) for clarity using reader-expectation principles (Williams' Style; Gopen & Swan 1990), without changing numbers, citations, claims or hedges. Use when asked to edit, tighten, clarify or review the writing of a paragraph or section, or to say why a passage is hard to read.
---

# Scientific style: diagnose, then revise

This skill edits how a scientific passage reads, not what it claims. It rests on two sources, which the user may want to read in the original: Joseph M. Williams, *Style: Lessons in Clarity and Grace* (with Gregory Colomb and Joseph Bizup in later editions), and George Gopen and Judith Swan, "The Science of Scientific Writing", *American Scientist* 78 (1990). Their shared idea is that a reader decides what a sentence is about from where things sit in it, so a writer controls clarity mostly by placement. Treat every principle below as a lens for diagnosis that the author may overrule. None of them has been shown in controlled reading experiments to speed comprehension of scientific text; they are well-tested craft, not measured law.

The unit of work is one paragraph, or one section paragraph by paragraph. Show the diagnosis before the revision, so the author can learn the move and reject any edit.

## What must not change

Scientific prose carries content that a style edit can quietly damage. Before returning a revision, check each item below against the original. If a clarity fix would require breaking one, do not make it; report the conflict instead.

1. Every number, unit, uncertainty and range stays exactly as written (`10.2 ± 0.3 nm`, `250 °C`, `~1 Å/cycle`). Do not round, convert, or replace a number with "most" or "about".
2. Every citation marker stays and stays attached to the claim it supports (`[12]`, `\cite{kim2021}`, `(Kim et al., 2021)`). Never add a citation.
3. Chemical formulas, phase names, sample IDs, precursor names and defined symbols stay verbatim (`TiO2`, `rutile`, `TDMAT`, `S-03`, `E_g`).
4. The set of claims stays the same. You may reorder, split, merge and re-emphasise; you may not add a claim, drop one, or merge two into a stronger one.
5. Hedge strength stays the same. Scientific verbs form a ladder of commitment: *demonstrates / shows* > *indicates* > *suggests* > *is consistent with* > *may*. Moving a claim up or down this ladder changes the science, not the style. The same holds for *likely*, *possibly*, *approximately*, *partially*.
6. The line between observation and interpretation stays where the author drew it. "The peak shifts to lower 2θ" is an observation; "indicating lattice expansion" is an interpretation. Do not fold an interpretation into the observation sentence as if measured.

`scripts/preserve_check.py` compares numbers, citations, formulas and hedge words between two versions and lists what differs. Run it on every revision:

```
python3 <skill-dir>/scripts/preserve_check.py before.txt after.txt
```

A clean report is necessary, not sufficient: it cannot see a claim that was reordered into a different meaning. Read the two versions side by side once more yourself.

## Sentence-level principles

**S1. Characters as subjects.** Each sentence tells a small story about someone or something doing something. Find the character, and make it the grammatical subject. In materials science the characters are usually materials, samples, layers, processes, measurements, or the authors ("we"). "The deposition of TiO2 on the RuO2 template results in rutile formation" has its real character (TiO2, or the template) buried in a prepositional phrase.

**S2. Actions as verbs.** When the action of a sentence sits in a noun (a nominalization: *formation, reduction, improvement, investigation, occurrence*) and the verb is empty (*is, occurs, results in, leads to, is observed, was performed*), the reader must reconstruct who did what. Turn the noun back into a verb: "a reduction in leakage current was observed" becomes "leakage current decreased". Keep a nominalization when it is a term of art (*nucleation, crystallization, densification*), when it names the topic of the previous sentence ("This densification..."), or when it replaces a long phrase that would otherwise repeat.

**S3. Short subject, verb close behind.** Readers hold the subject in memory until the verb arrives. A twenty-word subject, or a long clause between subject and verb, reads as an aside and costs attention. Move the long material after the verb, into its own sentence, or delete it.

**S4. Old before new (topic position).** The opening of a sentence should hold what the reader already knows: the previous sentence's stress, a term just defined, a sample already named. That gives the backward link. New material arriving in the opening position forces the reader to hold it without knowing why.

**S5. Stress at the end.** The last words before a full stop (or a colon or semicolon that closes a full clause) get the reader's emphasis. Put the new, important information there: the result, the number that matters, the surprise. Do not end on a reference to an instrument, a date, "respectively", or "as shown in Fig. 3" unless that is the point.

**S6. One stress-worthy item per stress position.** A sentence that delivers two or three new results has one place to emphasise them. Split it, or use a colon or semicolon to create a second stress position. Sentence length is not the problem; the number of new items per closing slot is.

**Passive voice is not a fault in itself.** Choose active or passive by S1 and S4: if the paragraph's story is about the film, "The films were annealed at 600 °C in O2" keeps the film as topic and is correct. Change a passive only when it hides a character the reader needs, or puts new information in the topic slot. Journal guides (Nature, Whitesides) prefer the active voice "when possible"; read that as the same rule, since "we" is often the right character for what the authors did.

**S7. Small sentence habits editors flag.** Follow *this* and *these* with a noun ("this shift", not "this") so the reference is clear. Complete every comparison ("a higher k than films on Ru", not "a higher k"). Unpack long noun stacks used as adjectives ("RuO2 bottom electrode surface oxygen vacancy density"). State your own results in the past tense and established knowledge, or what a figure displays, in the present. Define each abbreviation at first use and keep only those used several times.

## Paragraph-level principles

**P1. Consistent topic string.** List the first noun phrase (the topic) of each sentence in order. If the list jumps among unrelated things, the paragraph feels disorganised even when every sentence is grammatical. A clear paragraph keeps a small set of characters in the topic slots and introduces a new one only after it has appeared in a stress position.

**P2. Issue, then point.** A paragraph opens with a short issue (one or two sentences) that ends with its point: the claim the rest supports. A reader who reads only those sentences should know what the paragraph argues. In results paragraphs the point is the finding, not the figure number ("Fig. 2 shows XRD patterns" is not a point). Mensh and Kording's context-content-conclusion scheme ends a paragraph with its takeaway; the two fit together when the point appears early and the last sentence states what it implies. A paragraph whose only statement of the point is its last sentence makes the reader hold every detail without knowing why.

**P3. Coherence through key terms.** The words that carry the point should reappear through the paragraph, ideally in topic and stress positions. If the point says "rutile fraction" and the later sentences say "phase content", "crystallinity", "R/A ratio", the reader cannot tell whether these are one quantity or four. Pick one term per concept and hold it.

**P4. Context before novelty.** Tell the reader why something is coming before it comes: the question before the method, the expectation before the anomaly.

**P5. Gaps exposed by reordering.** After old-before-new reordering, a pair of sentences that still do not connect usually means a missing step in the reasoning, not a style problem. Name the missing link for the author ("why does a smaller lattice mismatch lower the nucleation barrier here?"). Do not write the step yourself unless the author's text already states it elsewhere; mark any supplied link as a suggestion to confirm.

**P6. Parallel form, one place per subject.** Give parallel points the same syntax ("on Ru, the films …; on RuO2, the films …"), so the reader compares content rather than decoding form. Cover each subject in one place; a paragraph that returns to the same sample after a detour ("zig-zag") should be reordered.

**P7. Structure matches intent.** The positions the structure emphasises (paragraph point, sentence stress) must hold what the author most wants the reader to take away. When the author's intended emphasis is unclear, ask, or state your guess as a caveat.

## Concision (after the structure is right)

Cut only what carries no content: redundant pairs (*each and every*, *final outcome*), words implied by others (*completely eliminated*, *past history*), empty openers (*It is worth noting that*, *It should be mentioned that*, *It is well known that* [followed by a citation]), metadiscourse that narrates the paper instead of advancing it (*In this section we will discuss*), subjective intensifiers and hype (*novel, facile, unique, remarkable, superb, highly, very, interesting*), performance words left without a number (*efficient, excellent stability*: give the value or cut), and stacked hedges (*may possibly suggest*). Reduce stacked hedges only when they say the same thing twice; keep the strength of the strongest remaining hedge (see "What must not change", item 5). Do not replace a hype word with a stronger claim; replace it with the number or remove it. Concision is the last step: a short sentence with the wrong topic is still unclear.

## Notes for Korean-authored English

Some patterns are common in English written by native Korean speakers and are worth checking first. Read `references/korean-authors.md` when the author is a Korean speaker or asks for it. In short: long front-loaded subjects (from verb-final Korean syntax, S3); chains of nominalizations joined by *of* (S2); paragraphs glued by *Also / In addition / Moreover* instead of a topic string (P1); the point placed only at the end of the paragraph rather than after the issue (P2). Article (*a / the / zero*) and preposition errors are grammar, not style. Fix them only if the author asks for line editing, and list them separately.

## Journal guidance

What Nature, Springer Nature, ACS, RSC, AIP and Wiley editors tell authors mostly agrees with the principles above. `references/journal-guidance.md` lists each source with what it actually says, word-usage rules (ACS), and section templates (Nature summary paragraph, title, abstract, conclusion). Read it when the user asks to follow a particular journal, or when revising a title, abstract or conclusion, which have conventions beyond paragraph style. Where a journal's author instructions conflict with this skill, the journal wins.

## Procedure

1. **State the point.** In one sentence, write what the paragraph seems to claim. If you cannot, report that first: the point sentence is missing or buried (P2).
2. **Map the sentences.** Make a table, one row per sentence: topic (first noun phrase), whether it is old or new to the reader, the main verb and whether it carries the action, subject length in words, and the stress (last phrase).
3. **Diagnose.** From the table, list findings, each tagged with its principle (S1–S7, P1–P7, concision) and quoting the text. Order them by effect on the reader, most damaging first. Three to seven findings is usual for a paragraph; do not pad.
4. **Revise.** Write the full revised paragraph. Mark with `[?]` any word you added that carries content the author did not state.
5. **Check preservation.** Run `scripts/preserve_check.py`, then read both versions against the six items in "What must not change". Fix any drift.
6. **Report** in the format below.

## Output format

```
Point (as I read it): <one sentence>

Sentence map:
| # | topic | old/new | verb (action?) | subject words | stress |

Findings:
1. [P2] "<quote>" — <what goes wrong for the reader>
2. [S2] ...

Revision:
<full paragraph>

What changed: <grouped, short; principle per group>
Preservation: <preserve_check result; anything moved on the hedge ladder or between observation and interpretation: none / list>
Caveats: <guesses about intended emphasis; gaps for the author to fill>
```

For a quick request ("just tighten this") give only Revision, What changed, and Preservation, but still do steps 1 to 5.

## What not to do

- Do not simplify technical content or replace precise terms with plain ones. The goal is that the reader finds the content where they expect it.
- Do not enforce a sentence word limit or a ban on the passive.
- Do not raise or lower claim strength to make a sentence "punchier".
- Do not rewrite a whole section into a different argument. Reordering paragraphs is in scope only if the author asks; otherwise say which paragraph seems out of place.
- Do not mix grammar nits into the style findings. If there are grammar errors, list them separately after the report.
- Do not rewrite silently. Every change should be traceable to a finding.

## Related public skills

`reader-expectations-prose` in quarto-dev/q2 (MIT) applies Gopen & Swan at sentence level. `argumentative-flow` in seandavi/scriptorium (MIT) restructures a manuscript section with strict preservation rules. This skill was written independently for materials-science writing; it adds Williams' character/action and paragraph principles, a preservation check script, and notes for Korean authors.
