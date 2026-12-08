# Worked example: a results paragraph on ALD TiO2

The input (`tio2_before.txt`) is a made-up paragraph written to contain common problems; it is not from a real paper, and the numbers in it are illustrative. The report below is the skill's output format, produced by following SKILL.md by hand. `tio2_after.txt` holds the revision.

**Point (as I read it):** TiO2 grown by ALD crystallizes as rutile on RuO2 but as anatase on Ru, and the rutile films have the higher dielectric constant, so RuO2 may suit DRAM capacitors.

**Sentence map**

| # | topic | old/new | verb (action?) | subject words | stress |
|---|---|---|---|---|---|
| 1 | The investigation of the effect of … | new | was performed (no) | 24 | was performed |
| 2 | Also, the XRD patterns | new | are shown (no) | 6 | in Fig. 2 |
| 3 | In the case of the films deposited on Ru, the formation | new | was observed / was formed (no) | 4 + frame | on RuO2 [14] |
| 4 | It is considered that the small lattice mismatch | new | results in (no) | 9 | nucleation barrier of rutile |
| 5 | In addition, a dielectric constant | new | was obtained (no) | 5 | respectively |
| 6 | Therefore, RuO2 | old | may be (weak) | 1 | high-k capacitors in DRAM |

**Findings**

1. [P2] The point (anatase on Ru, rutile on RuO2) first appears in sentence 3, inside a subordinate frame. Sentences 1 and 2 describe the work and point at a figure, so a reader skimming the opening learns no result.
2. [S2, S3] Sentence 1: "The investigation of the effect of the bottom electrode on the crystallization of TiO2 films grown by ALD using TDMAT and O3 at 250 °C was performed." The action (investigate) is a noun, the verb is empty, and the reader carries a 24-word subject to reach "was performed", which is also the stress.
3. [P1] Topic string: investigation / XRD patterns / formation / It / a dielectric constant / RuO2. Nothing recurs except at the end, and "Also" and "In addition" stand in for links the topics should make.
4. [S2] "the formation of the anatase phase was observed", "results in a reduction of the nucleation barrier", "for the realization of high-k capacitors": three actions hidden in nouns.
5. [S5] Sentence 5 ends on "respectively", so the key number (83) is not in the stress position.
6. [P5] Gaps, for the author, not filled here: the mismatch argument explains rutile on RuO2 but not why Ru gives anatase (what is the mismatch or surface state for Ru under O3?); and "suitable electrode for DRAM" rests on dielectric constant alone, with no leakage current in the paragraph.

**Revision**

> We grew TiO2 films by ALD from TDMAT and O3 at 250 °C on Ru and RuO2 bottom electrodes to examine how the electrode affects crystallization. XRD patterns (Fig. 2) show that the films crystallized as anatase on Ru but as rutile on RuO2 [14]. Rutile on RuO2 is considered to form because the lattice mismatch between RuO2 and rutile TiO2 is small (~2 %), which lowers the nucleation barrier of rutile. Films on Ru had a dielectric constant of 38; films on RuO2 had 83. RuO2 may therefore be a suitable electrode for high-k capacitors in DRAM.

**What changed.** The work is stated with its actor and verb, and the result moves to sentence 2 (P2, S2, S3). Each later sentence opens with something the previous one ended on: rutile on RuO2, then films on Ru and RuO2, then RuO2 (S4, P1); "Also" and "In addition" are gone because the topics now carry the links. The mismatch sentence keeps its hedge ("is considered") and ends on the nucleation barrier (S5). The dielectric constants are split around a semicolon so 83 closes the sentence (S5, S6). Nominalizations became verbs (S2).

**Preservation.** `preserve_check.py` reports three differences, all accounted for: RuO2 appears twice more because it is now repeated as a topic; "shown" (figure pointer) became "show" (XRD shows an observation), which states the same observation at the same level. No number, citation or formula changed. The hedges "is considered" and "may" are kept at the same strength. Nothing moved between observation and interpretation.

**Caveats.** I assumed the phase result, not the method, is what the paragraph should lead with. Citation [14] sat at the end of the rutile clause and stays there; if [14] reports rutile on RuO2 in earlier work rather than supporting this measurement, it should read "as reported for … [14]", which only the author can decide. "Bottom electrodes" in sentence 1 makes explicit that the films sat on Ru and RuO2, which the original states only in sentence 3.
