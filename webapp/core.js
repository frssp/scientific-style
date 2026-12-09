/* scientific-style webapp core: pure functions shared by the page and the tests.
 * No DOM access here. Works in browsers and in Node (module.exports at the bottom).
 */
(function (root) {
  "use strict";

  // ---------------------------------------------------------------------------
  // Principles (labels shown in the UI; definitions live in SKILL.md)
  // ---------------------------------------------------------------------------
  const PRINCIPLES = {
    S1: { name: "Characters as subjects", ko: "인물(행위자)을 주어로" },
    S2: { name: "Actions as verbs", ko: "행위는 동사로 (명사화 줄이기)" },
    S3: { name: "Short subject, verb close", ko: "짧은 주어, 동사는 바로 뒤" },
    S4: { name: "Old before new", ko: "아는 정보 먼저, 새 정보 뒤" },
    S5: { name: "Stress at the end", ko: "강조할 내용은 문장 끝에" },
    S6: { name: "One item per stress position", ko: "강조 위치당 새 정보 하나" },
    S7: { name: "Sentence habits", ko: "this+명사, 비교 완결, 명사 나열 등" },
    P1: { name: "Consistent topic string", ko: "문장 주제의 일관성" },
    P2: { name: "Issue, then point", ko: "문제 제기 후 바로 요점" },
    P3: { name: "Key terms held", ko: "핵심 용어 일관 유지" },
    P4: { name: "Context before novelty", ko: "새 내용 전에 맥락" },
    P5: { name: "Gap in reasoning", ko: "논리 연결 누락" },
    P6: { name: "Parallel form, one place", ko: "병렬 구조, 한 곳에서 다루기" },
    P7: { name: "Structure matches intent", ko: "구조가 의도와 일치" },
    C: { name: "Concision", ko: "간결성 (군더더기, 과장)" },
    G: { name: "Grammar (separate)", ko: "문법 (스타일과 별개)" },
  };

  function normPrinciple(p) {
    if (!p) return "C";
    let s = String(p).trim().toUpperCase().replace(/[\[\]\s]/g, "");
    if (s.startsWith("CONCIS")) return "C";
    if (s.startsWith("GRAM")) return "G";
    const m = s.match(/^([SP])(\d)/);
    if (m && PRINCIPLES[m[1] + m[2]]) return m[1] + m[2];
    return PRINCIPLES[s] ? s : "C";
  }

  // ---------------------------------------------------------------------------
  // Preservation check: a port of skills/scientific-style/scripts/preserve_check.py.
  // tests/test_webapp.py checks that both give the same result on shared cases.
  // Python's \w and \b are Unicode-aware; JS needs \p{L}\p{N} with the u flag.
  // ---------------------------------------------------------------------------
  const W = "[\\p{L}\\p{N}_]";
  const B_START = "(?<!" + W + ")(?=" + W + ")";
  const B_END = "(?<=" + W + ")(?!" + W + ")";
  const B = "(?:" + B_START + "|" + B_END + ")";

  const UNIT =
    "(?:\\s?(?:%|°C|K|eV|meV|nm|µm|um|mm|cm|Å|A/cycle|Å/cycle|nm/cycle|s|ms|min|h|" +
    "Pa|mPa|Torr|mTorr|sccm|V|mV|MV/cm|A/cm2|A/cm²|F|fF|µF|Ω|ohm|J|mJ|W|" +
    "g/cm3|g/cm³|at\\.%|wt\\.%|cycles?))?";
  const NUMBER_SRC =
    "(?<![\\p{L}\\p{N}_.])[-−~≈<>≤≥]?\\d+(?:[.,]\\d+)?(?:\\s?(?:±|\\+/-)\\s?\\d+(?:\\.\\d+)?)?" +
    UNIT + "(?!" + W + ")";
  const CITATION_SRC =
    "\\\\cite[pt]?\\*?\\{[^}]*\\}" +
    "|\\[\\d+(?:\\s*[-–,]\\s*\\d+)*\\]" +
    "|\\([A-Z][A-Za-z\\-]+(?: et al\\.)?(?: and [A-Z][A-Za-z\\-]+)?,? \\d{4}[a-z]?\\)";
  const FORMULA_SRC =
    B + "(?:[A-Z][a-z]?\\d*){2,}" + B +
    "|" + B + "[A-Z][a-z]?\\d+" + B +
    "|" + B + "[A-Z]+-\\d+" + B +
    "|" + B + "[A-Za-z]+_[A-Za-z0-9]+" + B;
  const HEDGES = [
    "demonstrate", "demonstrates", "demonstrated", "prove", "proves", "proved",
    "show", "shows", "showed", "shown", "confirm", "confirms", "confirmed",
    "indicate", "indicates", "indicated", "suggest", "suggests", "suggested",
    "imply", "implies", "implied", "consistent with", "may", "might", "could",
    "likely", "unlikely", "possibly", "possible", "probably", "presumably",
    "considered", "believed", "expected", "assumed", "proposed",
    "appear", "appears", "appeared", "seem", "seems", "approximately", "about",
    "roughly", "partially", "partly", "largely", "mainly", "clearly", "evidently",
    "significantly", "not", "no",
  ];
  const escRe = (s) => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  const HEDGE_SRC =
    B + "(" + HEDGES.slice().sort((a, b) => b.length - a.length).map(escRe).join("|") + ")" + B;

  function normSpace(s) {
    return s.replace(/−/g, "-").replace(/\+\/-/g, "±").replace(/\s+/g, " ").trim();
  }

  function count(map, key) {
    map.set(key, (map.get(key) || 0) + 1);
  }

  function extract(text) {
    const cites = new Map(), numbers = new Map(), formulas = new Map(), hedges = new Map();
    for (const m of text.matchAll(new RegExp(CITATION_SRC, "gu"))) count(cites, normSpace(m[0]));
    const stripped = text.replace(new RegExp(CITATION_SRC, "gu"), " ");
    for (const m of stripped.matchAll(new RegExp(NUMBER_SRC, "gu"))) count(numbers, normSpace(m[0]));
    for (const m of stripped.matchAll(new RegExp(FORMULA_SRC, "gu"))) {
      const t = m[0];
      const upper = (t.match(/[A-Z]/g) || []).length;
      if (/\d/.test(t) || upper >= 2) count(formulas, t);
    }
    for (const m of text.matchAll(new RegExp(HEDGE_SRC, "giu"))) count(hedges, m[1].toLowerCase());
    return { numbers, citations: cites, formulas_ids: formulas, hedges };
  }

  function preserveCheck(before, after) {
    const a = extract(before), b = extract(after);
    const differences = {};
    let changed = false;
    for (const kind of Object.keys(a)) {
      const keys = Array.from(new Set([...a[kind].keys(), ...b[kind].keys()])).sort();
      const rows = [];
      for (const k of keys) {
        const x = a[kind].get(k) || 0, y = b[kind].get(k) || 0;
        if (x !== y) rows.push({ item: k, before: x, after: y });
      }
      differences[kind] = rows;
      if (rows.length) changed = true;
    }
    // Hard = a number or citation count changed, or a formula/ID appeared or vanished.
    // A formula repeated more or less often (RuO2 4 -> 6) is usually a legitimate repetition,
    // and hedge counts can move legitimately (a deleted "It was shown that"), so both are "review".
    for (const kind of Object.keys(differences))
      for (const r of differences[kind])
        r.level =
          kind === "numbers" || kind === "citations" ? "hard"
          : kind === "formulas_ids" ? (r.before === 0 || r.after === 0 ? "hard" : "review")
          : "review";
    const all = Object.values(differences).flat();
    const hard = all.filter((r) => r.level === "hard").length;
    return { changed, hard, review: all.length - hard, differences };
  }

  // ---------------------------------------------------------------------------
  // Word diff (LCS on tokens incl. whitespace) for the before/after view
  // ---------------------------------------------------------------------------
  function tokenize(s) {
    return s.match(/\s+|[\p{L}\p{N}_]+(?:[.,'’\-/][\p{L}\p{N}_]+)*|[^\s\p{L}\p{N}_]/gu) || [];
  }

  function diffWords(a, b, minKeep) {
    if (minKeep == null) minKeep = 3;
    const x = tokenize(a), y = tokenize(b);
    const n = x.length, m = y.length;
    const dp = Array.from({ length: n + 1 }, () => new Uint32Array(m + 1));
    for (let i = n - 1; i >= 0; i--)
      for (let j = m - 1; j >= 0; j--)
        dp[i][j] = x[i] === y[j] ? dp[i + 1][j + 1] + 1 : Math.max(dp[i + 1][j], dp[i][j + 1]);
    const ops = [];
    let i = 0, j = 0;
    const push = (type, t) => {
      const last = ops[ops.length - 1];
      if (last && last.type === type) last.text += t;
      else ops.push({ type, text: t });
    };
    while (i < n && j < m) {
      if (x[i] === y[j]) { push("eq", x[i]); i++; j++; }
      else if (dp[i + 1][j] >= dp[i][j + 1]) { push("del", x[i]); i++; }
      else { push("ins", y[j]); j++; }
    }
    while (i < n) push("del", x[i++]);
    while (j < m) push("ins", y[j++]);
    return cleanupDiff(ops, minKeep);
  }

  // A heavy rewrite diffed word by word interleaves fragments ("ofto", "thea") and is unreadable.
  // Fold short unchanged runs (fewer than `minKeep` words) that sit between changes into the
  // change, then emit each change as one deleted block followed by one inserted block.
  function cleanupDiff(ops, minKeep) {
    const words = (s) => (s.match(/[\p{L}\p{N}]+/gu) || []).length;
    const out = [];
    let del = "", ins = "";
    const flush = () => {
      if (del) out.push({ type: "del", text: del });
      if (ins) out.push({ type: "ins", text: ins });
      del = ins = "";
    };
    for (let k = 0; k < ops.length; k++) {
      const o = ops[k];
      if (o.type === "del") del += o.text;
      else if (o.type === "ins") ins += o.text;
      else {
        const between = (del || ins) && k < ops.length - 1;
        if (between && words(o.text) < minKeep) { del += o.text; ins += o.text; }
        else { flush(); out.push(o); }
      }
    }
    flush();
    return out.filter((o) => o.text);
  }

  // ---------------------------------------------------------------------------
  // Document handling
  // ---------------------------------------------------------------------------
  function cleanLatex(src) {
    let s = src.replace(/\r\n?/g, "\n");
    const begin = s.indexOf("\\begin{document}");
    if (begin >= 0) s = s.slice(begin + "\\begin{document}".length);
    s = s.replace(/\\end\{document\}[\s\S]*$/, "");
    s = s.replace(/(^|[^\\])%.*$/gm, "$1");
    s = s.replace(/\\begin\{(figure|table|equation|align|thebibliography)\*?\}[\s\S]*?\\end\{\1\*?\}/g, "\n");
    s = s.replace(/\\(section|subsection|subsubsection|paragraph)\*?\{([^}]*)\}/g, "\n\n# $2\n\n");
    s = s.replace(/\\(maketitle|bibliography\{[^}]*\}|bibliographystyle\{[^}]*\})/g, "");
    return s;
  }

  // Split into blocks. kind: "para" (analysed), "heading", "skip" (captions, references, short lines).
  function splitDocument(text) {
    const t = text.replace(/\r\n?/g, "\n").replace(/[ \t]+\n/g, "\n");
    const raw = t.split(/\n\s*\n/);
    const blocks = [];
    let inRefs = false;
    for (let r of raw) {
      const s = r.replace(/\s*\n\s*/g, " ").replace(/-\s(?=[a-z])/g, (m) => m).trim();
      if (!s) continue;
      const head = s.replace(/^#+\s*/, "");
      const isHeading =
        /^#+\s/.test(s) ||
        (s.length < 80 && !/[.?!:]$/.test(s) && s.split(/\s+/).length <= 10);
      if (isHeading) {
        inRefs = /^(\d+\.?\s*)?(references|bibliography|acknowledg|참고\s*문헌)/i.test(head);
        blocks.push({ kind: "heading", text: head });
        continue;
      }
      const isCaption = /^(fig(ure)?\.?|table|scheme)\s*\d+/i.test(s);
      const words = s.split(/\s+/).length;
      blocks.push({ kind: inRefs || isCaption || words < 12 ? "skip" : "para", text: s });
    }
    let id = 0;
    for (const b of blocks) if (b.kind === "para") b.id = "p" + ++id;
    return blocks;
  }

  // Find an exact quote inside a paragraph; fall back to whitespace/quote-normalised and
  // case-insensitive matching. Returns {start, end} in paragraph coordinates, or null.
  function locateQuote(para, quote, from) {
    if (!quote) return null;
    const q = quote.trim().replace(/^["“']|["”']$/g, "").replace(/\s*(\.\.\.|…)\s*$/, "");
    if (q.length < 2) return null;
    let i = para.indexOf(q, from || 0);
    if (i < 0) i = para.indexOf(q);
    if (i >= 0) return { start: i, end: i + q.length };
    // Normalised search: build map from normalised index to original index.
    const norm = (s) => s.replace(/[“”]/g, '"').replace(/[‘’]/g, "'").replace(/[–—]/g, "-");
    const map = [];
    let np = "";
    let prevSpace = false;
    const P = norm(para);
    for (let k = 0; k < P.length; k++) {
      const ch = P[k];
      if (/\s/.test(ch)) {
        if (prevSpace) continue;
        np += " "; map.push(k); prevSpace = true;
      } else { np += ch.toLowerCase(); map.push(k); prevSpace = false; }
    }
    const nq = norm(q).replace(/\s+/g, " ").toLowerCase();
    const j = np.indexOf(nq);
    if (j >= 0) return { start: map[j], end: map[j + nq.length - 1] + 1 };
    return null;
  }

  // Turn annotations with offsets into non-overlapping segments for rendering.
  function segments(text, spans) {
    const cuts = new Set([0, text.length]);
    for (const s of spans) { cuts.add(s.start); cuts.add(s.end); }
    const pts = Array.from(cuts).sort((a, b) => a - b);
    const out = [];
    for (let k = 0; k < pts.length - 1; k++) {
      const a = pts[k], b = pts[k + 1];
      if (a === b) continue;
      const ids = spans.filter((s) => s.start <= a && s.end >= b).map((s) => s.id);
      out.push({ text: text.slice(a, b), ids });
    }
    return out;
  }

  // Group paragraphs into batches of at most maxChars (and maxN paragraphs) for one LLM call.
  function batchParagraphs(paras, maxChars, maxN) {
    const out = [];
    let cur = [], size = 0;
    for (const p of paras) {
      if (cur.length && (size + p.text.length > maxChars || cur.length >= maxN)) {
        out.push(cur); cur = []; size = 0;
      }
      cur.push(p); size += p.text.length;
    }
    if (cur.length) out.push(cur);
    return out;
  }

  // ---------------------------------------------------------------------------
  // LLM output parsing
  // ---------------------------------------------------------------------------
  function parseJSON(text) {
    if (!text) throw new Error("empty response");
    let s = text.trim();
    const fence = s.match(/```(?:json)?\s*([\s\S]*?)```/);
    if (fence) s = fence[1].trim();
    try { return JSON.parse(s); } catch (e) { /* fall through */ }
    const a = s.indexOf("{"), b = s.lastIndexOf("}");
    if (a >= 0 && b > a) {
      const cut = s.slice(a, b + 1);
      try { return JSON.parse(cut); } catch (e) {
        // Common model slip: trailing commas.
        return JSON.parse(cut.replace(/,\s*([}\]])/g, "$1"));
      }
    }
    throw new Error("no JSON object in response");
  }

  // ---------------------------------------------------------------------------
  // Prompts. The skill text (SKILL.md and references) is passed in as `skill`,
  // so the page always uses the same rules as the Claude Code skill.
  // ---------------------------------------------------------------------------
  function contextBlock(skill, opts) {
    let s = "=== SKILL: scientific-style (follow these rules) ===\n" + skill.skill + "\n";
    if (opts.korean && skill.korean)
      s += "\n=== REFERENCE: references/korean-authors.md (the author is a Korean speaker) ===\n" + skill.korean + "\n";
    if (opts.journal && skill.journal)
      s += "\n=== REFERENCE: references/journal-guidance.md ===\nTarget journal: " + opts.journal +
        ". Where that journal's guidance applies, follow it.\n" + skill.journal + "\n";
    return s;
  }

  function correctPrompt(skill, paragraph, opts) {
    return (
      "MODE: correct\n" + contextBlock(skill, opts) +
      "\n=== TASK ===\n" +
      "Apply the skill's Procedure (steps 1 to 5) to the paragraph below. You cannot run scripts; " +
      "the page runs preserve_check after you answer, so check the six items in \"What must not change\" yourself.\n" +
      (opts.note ? "Author's note about intent: " + opts.note + "\n" : "") +
      "Answer with ONE JSON object and nothing else, with these keys:\n" +
      "{\n" +
      '  "point": "one sentence: what the paragraph seems to claim (or say the point is missing/buried)",\n' +
      '  "sentence_map": [{"n":1,"topic":"first noun phrase","old_new":"old|new","verb":"main verb","action_in_verb":true,"subject_words":4,"stress":"last phrase"}],\n' +
      '  "findings": [{"principle":"S2","quote":"EXACT substring of the original","problem":"what goes wrong for the reader"}],\n' +
      '  "revision": "the full revised paragraph; mark any added content word the author did not state with [?]",\n' +
      '  "changes": [{"principle":"S2","what":"short description of the change"}],\n' +
      '  "hedge_notes": "any hedge-word count you changed and why the strength stays the same, or \\"none\\"",\n' +
      '  "caveats": ["guesses about intended emphasis; gaps for the author to fill"],\n' +
      '  "grammar": ["grammar issues, listed separately from style, or empty"]\n' +
      "}\n" +
      "Findings: 3 to 7, most damaging first, principle codes S1-S7, P1-P7, or C for concision. " +
      "Every quote must be copied character for character from the original. Write the diagnosis text in " +
      (opts.lang === "en" ? "English" : "Korean, keeping technical and principle terms in English") +
      "; the revision stays in English.\n" +
      "\n=== PARAGRAPH ===\n" + paragraph + "\n"
    );
  }

  function repairPrompt(skill, original, prev, check) {
    const rows = [];
    for (const [kind, list] of Object.entries(check.differences))
      for (const r of list) if (r.level === "hard" || kind === "hedges") rows.push(`- [${kind}] ${JSON.stringify(r.item)}: original has ${r.before}, revision has ${r.after}`);
    return (
      "MODE: repair\n" +
      "You revised a scientific paragraph for style. An automatic check found that the revision changed content " +
      "that a style edit must keep. Rules: every number with unit, citation marker, chemical formula / sample ID " +
      "stays exactly as written and as often as written; hedge strength stays the same (demonstrates/shows > " +
      "indicates > suggests > is consistent with > may).\n\nDifferences:\n" + rows.join("\n") +
      "\n\nFix the revision so the numbers, citations and formulas match the original. For each hedge-word " +
      "difference, either restore the word or explain in hedge_notes why the claim strength is unchanged " +
      "(e.g. a deleted 'It was shown that' frame). Keep all other improvements.\n" +
      'Answer with ONE JSON object: {"revision": "...", "hedge_notes": "..."}\n' +
      "\n=== ORIGINAL ===\n" + original + "\n\n=== YOUR REVISION ===\n" + prev + "\n"
    );
  }

  function annotatePrompt(skill, batch, opts) {
    const paras = batch.map((p) => `[${p.id}]\n${p.text}`).join("\n\n");
    return (
      "MODE: annotate\n" + contextBlock(skill, opts) +
      "\n=== TASK ===\n" +
      "You are a second reader marking a manuscript. Do NOT rewrite anything. For each paragraph below, run steps 1 to 3 " +
      "of the skill's Procedure silently and report only the findings, as annotations anchored to exact text.\n" +
      (opts.note ? "Author's note: " + opts.note + "\n" : "") +
      "Answer with ONE JSON object and nothing else:\n" +
      "{\n" +
      '  "paragraphs": [{"id":"p1","point":"one sentence: what the paragraph claims, or \\"point missing/buried\\"",\n' +
      '    "annotations": [{"quote":"EXACT substring, 2 to 25 words","principle":"S2","severity":"high|medium|low",\n' +
      '      "comment":"what goes wrong for the reader","hint":"direction of a fix in a few words, not a rewrite"}]}]\n' +
      "}\n" +
      "Rules: principle codes S1-S7, P1-P7, C (concision) or G (grammar, only clear errors). " +
      "For paragraph-level issues (P1, P2, P3, P6) quote the sentence or phrase where the problem shows most. " +
      "Quote character for character; the page highlights by string match and drops quotes it cannot find. " +
      "Usually 1 to 5 annotations per paragraph, most damaging first; zero is fine for a clear paragraph. Do not pad. " +
      "severity: high = the reader loses the point or misreads; medium = the reader slows down; low = polish. " +
      "Never suggest changing numbers, citations, formulas or hedge strength. Write point/comment/hint in " +
      (opts.lang === "en" ? "English" : "Korean, keeping technical and principle terms in English") + ".\n" +
      "\n=== PARAGRAPHS ===\n" + paras + "\n"
    );
  }

  // ---------------------------------------------------------------------------
  // Rule-based marks (no LLM). Cheap, deterministic, shown as "rule" source.
  // ---------------------------------------------------------------------------
  const RULES = [
    { p: "C", re: /\b(It is worth (noting|mentioning) that|It should be (noted|mentioned|emphasi[sz]ed) that|It is well known that|It is (important|interesting) to note that|Note that)\b/gi, c: "빈 도입구 (empty opener). 바로 주장으로 시작." },
    { p: "C", re: /\b(In this (section|paper|work|study),? we (will )?(discuss|describe|present|investigate))\b/gi, c: "논문을 서술하는 metadiscourse. 내용으로 바로." },
    { p: "C", re: /\b(novel|facile|remarkabl[ey]|superb|unprecedented|outstanding|excellent|extraordinar(y|ily)|interestingly|surprisingly|very|highly|extremely)\b/gi, c: "주관적 강조어/hype. 수치로 대체하거나 삭제." },
    { p: "C", re: /\b(may possibly|might possibly|could possibly|may potentially|could potentially|seems? to suggest|appears? to indicate|may suggest the possibility)\b/gi, c: "겹친 hedge. 같은 뜻이 반복되면 하나만 (강도는 유지)." },
    { p: "C", re: /\b(each and every|final outcome|past history|completely eliminated?|absolutely essential|basic fundamentals?|future prospects?)\b/gi, c: "중복 표현 (redundant pair)." },
    { p: "S2", re: /\b(was|were|is|are|been) (performed|carried out|conducted|achieved|obtained|observed|realized|accomplished)\b/gi, c: "빈 동사 + 명사화 가능성. 실제 행위를 동사로." },
    { p: "S2", re: /\b(results? in|leads? to|gives? rise to|brings? about) (a|an|the) \w+(tion|ment|ance|ence)\b/gi, c: "명사화된 행위 (results in a reduction → reduces)." },
    { p: "S2", re: /\b(the|a|an) \w+(tion|ment|ance|ence) of (the |a |an )?\w+ (\w+ )?of\b/gi, c: "of로 이어진 명사화 사슬. 행위자와 동사를 찾아 재구성." },
    { p: "S5", re: /,? respectively\s*[.]/gi, c: "문장 끝(stress position)이 'respectively'. 짝을 문장 안에서 바로 대응." },
    { p: "S5", re: /\b(as shown in|as seen in|as presented in|as depicted in) (Fig(ure)?s?\.?|Table) ?\d+[a-z]?\s*[.]/gi, c: "문장 끝이 그림 참조. 결과가 끝에 오도록 그림 참조는 앞이나 괄호로." },
    { p: "S7", re: /(^|[.!?]\s+)(This|These|That|Those) (is|are|was|were|shows?|suggests?|indicates?|implies|can|could|may|might|leads?|results?|means?)\b/g, c: "this/these 다음에 명사가 없음. 'this shift'처럼 무엇인지 명시." },
    { p: "P1", re: /(^|[.!?]\s+)(Also|In addition|Moreover|Furthermore|Additionally),/g, c: "접속어로 문장을 잇는 패턴. topic string으로 연결되는지 확인." },
    { p: "S1", re: /(^|[.!?]\s+)It (is|was) (considered|believed|thought|suggested|expected|assumed|found|observed|shown) that\b/g, c: "'It is ~ that' 구문. 누가 그렇게 보는지 주어로 (hedge 강도는 유지)." },
  ];

  function ruleMarks(text) {
    const out = [];
    for (const r of RULES) {
      r.re.lastIndex = 0;
      for (const m of text.matchAll(r.re)) {
        // Skip a leading sentence boundary captured by (^|[.!?]\s+).
        const lead = m[1] && /^(|[.!?]\s+)$/.test(m[1]) && r.re.source.startsWith("(^|") ? m[1].length : 0;
        const start = m.index + lead, end = m.index + m[0].length;
        if (end > start) out.push({ start, end, principle: r.p, comment: r.c, severity: "low", source: "rule" });
      }
    }
    return out;
  }

  const api = {
    PRINCIPLES, normPrinciple, extract, preserveCheck, diffWords, tokenize,
    cleanLatex, splitDocument, locateQuote, segments, batchParagraphs, parseJSON,
    correctPrompt, repairPrompt, annotatePrompt, ruleMarks,
  };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.SSCore = api;
})(typeof window !== "undefined" ? window : globalThis);
