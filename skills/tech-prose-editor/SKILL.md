---
name: tech-prose-editor
description: "Edit technical READMEs, engineering blogs, docs, and release notes for crisp reader clarity (Mode A: Anti-Slop) or preserve authentic author voice and Pangram human-authorship signal (Mode B: Author-Seeded Minimum-Diff Copy-Edit). Empirically grounded in Pangram 4.2 ablations (showing lexical synonym-swapping spikes humanizer_score 16.2x with zero fraction_human gain). Use when asked to clean up a README, tighten a blog post or technical doc, strip AI filler from docs, fix typos/grammar without losing human voice, or audit technical prose with Pangram 4.2."
---

# tech-prose-editor: Evidence-Based Technical Prose & README Editor

Built from controlled Pangram 4.2 ablations (synthetic ablations, real English and Turkish blog/README revisions, and pre-2022 human controls). Designed for Markdown READMEs, engineering blogs, docs, and release notes.

> **Disclosure rule:** Editing style never replaces transparent AI-use disclosure in academic, peer-reviewed, or institutional venues.

## 1. Choose the Mode First (Do Not Mix Them)

Empirical testing on Pangram 4.2 proved two facts:
1. **An LLM rewriting its own draft improves human readability, not `fraction_human`.** Even with zero cliché hits, high sentence-length variance (`CV = 0.58`), and non-English output, LLM-originated prose stays `fraction_ai = 1.0`.
2. **Surface synonym-swapping backfires.** Swapping buzzwords or em-dashes while leaving sentence skeletons intact gave `Δ fraction_human = 0.0` while spiking Pangram's paraphraser detector **`humanizer_score` 16.2x** (`0.00157 -> 0.02549`).

Pick the right mode before touching a single line:

| Situation | Mode | Goal |
|---|---|---|
| Existing LLM-drafted README, docs, PR description, model/dataset card | **Mode A — Anti-Slop / Reader Clarity** | Cut filler by 25–40% so an engineer understands what the repo does and runs it in 60 seconds; keep `humanizer_score` near zero (`< 0.002`). |
| Blog post, essay, engineering story, or README where genuine author voice & `fraction_human` matter | **Mode B — Author-Seeded / Human-First Copy-Edit** | Author writes the raw draft first; agent acts strictly as a minimum-diff copy editor without rewriting human syntax into LLM prose. |

---

## 2. Mode A — Anti-Slop / Reader Clarity (LLM-Drafted Tech Docs)

### Hard Rules
1. **Delete > Rewrite (Never Synonym-Swap).** If a clause is fluff (`"in today's rapidly evolving landscape"`, `"highlighting its effectiveness"`, `"ensuring seamless integration"`), **delete the clause**. Never replace `"leverages"` -> `"utilizes"` or `"pivotal"` -> `"important"` on top of the same bloated sentence.
2. **Freeze Every Technical Fact.** Keep all numbers, benchmarks, flags, file paths, commands, API endpoints, license names, and caveats verbatim. Verify commands and paths against the repository before keeping them.
3. **Kill Structural LLM Patterns:**
   - **Template openers/closers:** Cut throat-clearing intros and `"Overall / Taken together / Looking ahead"` wrap-ups. Start sentence 1 with what the tool does and what problem it solves.
   - **Participial tails:** Cut trailing `", highlighting..."`, `", demonstrating..."`, `", enabling..."`, `", making it ideal for..."`.
   - **Nominalizations:** Turn `"performs an evaluation of"` -> `"evaluates"`, `"conducts a comparison"` -> `"compares"`.
   - **Negative parallelism & triads:** Cut `"not just X, but Y"`, `"isn't merely A; it's B"`, and abstract 3-item adjective lists (`"fast, robust, and scalable"`).
   - **Em-dash & bold-lead spam:** Avoid repeated `**Label** — explanation` walls and decorative em-dashes (`—`). Use plain sentences, short bullets, or compact tables.
4. **Watch Out for "Terse Engineer" LLM Clichés.** When told to "sound like an engineer", LLMs fall into a high-probability sub-register (`"Known blind spot:"`, `"pass untouched"`, `"stateless by design"`, `"Too noisy for real traffic."`, `"bumped recall to"`). Prefer plain, direct prose tied to concrete files, flags, and failure outputs.
5. **State Limitations Plainly.** Put real limitations and broken edge cases directly where they belong instead of hiding them in a polished `"Future Work"` section.

### Mode A Workflow
1. Keep a clean git baseline so diffs are inspectable.
2. Cut fluff, flatten structure, anchor every claim in a real number/path/command, and keep READMEs concise (typically 30–110 lines unless complex hardware/multi-service setup requires more).
3. Verify every retained number, command, flag, and file path against the original source so zero facts drift.

---

## 3. Mode B — Author-Seeded / Human-First Copy-Edit

Use Mode B whenever the user wants authentic voice and genuine human-written signal (`fraction_human`).

### Hard Rules
1. **Require Human Seed Text First.** If the user hasn't provided a draft yet, ask for 5–12 rough bullets, raw notes, or a quick draft in their own words (any language — typos and rough grammar are good!). Do **not** generate a full draft from scratch and pretend to humanize it afterward.
2. **Minimum-Diff Token Lock (Typos + Clean Grammar Only).** You may fix:
   - objective spelling, punctuation, and non-native grammar errors (verified on real English and Turkish blog posts: fixing typos AND awkward grammar while preserving the author's structure, bullet style, and code comments kept **`fraction_human = 1.0000`** and **`humanizer_score = 0.00000`**),
   - broken Markdown formatting, code fences, or links,
   - factual/numeric mismatches verified against code/logs.
   **Stop there.** Do NOT rewrite paragraphs from scratch, add LLM framing/summary sentences, or convert plain bullets into `**Bold-lead:**` templates.
3. **Zero LLM Glue or Structural Polish.** Never insert bridge sentences (`"The architecture is straightforward:"`, `"Let's break this down:"`), intro/summary paragraphs, unrequested `###` subheadings, `**Bold-lead:**` bullet rewrites, or rewritten inline code comments. Live Pangram 4.2 validation proved that "nicely polishing" a 100% human technical doc with headings, bold-lead bullets, and smooth phrasing drops `fraction_human` from **`1.0000` to `0.0000`** (`1.0000 AI-Assisted`), whereas fixing only typos and adding a bare code fence keeps **`fraction_human = 1.0000`** and **`humanizer_score = 0.00000`**.
4. **Preserve Natural Human Asymmetry:**
   - Keep natural contractions (`don't`, `won't`, `it's`).
   - Keep ordinary word repetition — real human technical writing reuses concrete nouns/verbs (`TTR ~0.55–0.65`) instead of rotating synonyms (`TTR ~0.75–0.86`).
   - Keep uneven sentence and paragraph lengths (a 4-word verdict next to a dense 45-word technical explanation).
   - Keep the author's own phrasing, parenthetical remarks, and blunt opinions.
5. **Propose Deletions or Questions, Not Rewrites.** If a paragraph is unclear or missing a benchmark, leave a short `[NOTE: add exact latency here]` or ask the author for one raw sentence instead of ghostwriting it.

### Mode B Edit Budget
- Aim for **< 10–15% token edit distance** from the author's raw draft.
- If a suggested change touches > 30% of the author's words in a paragraph, revert it and ask the author to rephrase that spot themselves.

---

## 4. Optional Audit with Pangram 4.2

When the user provides `PANGRAM_API_KEY` in the environment (never write API keys to disk, git, or logs), run the bundled zero-dependency Python 3 helper `scripts/pangram_audit.py` (located alongside this `SKILL.md`) to verify both `fraction_human` and `humanizer_score`:

```bash
# Single file (Realtime API: $0.05 / 100 words)
PANGRAM_API_KEY="..." python3 scripts/pangram_audit.py realtime path/to/doc.md

# Multiple files / before-vs-after comparison (Bulk API: 20% cheaper, $0.04 / 100 words)
PANGRAM_API_KEY="..." python3 scripts/pangram_audit.py bulk before.md after.md
```

### Interpreting Audit Output
- **`humanizer_score` jumped > 0.01 (or > 3x baseline):** You synonym-swapped or lightly paraphrased LLM prose. Revert the surface paraphrase; either delete fluff cleanly (Mode A) or switch to an author-written draft (Mode B).
- **Mode A target:** Word count down 20–40%, zero dropped technical facts, and `humanizer_score < 0.005`. Do not chase `fraction_human` on an LLM-authored draft.
- **Mode B target:** `fraction_human` preserved close to the raw author draft (`>= 0.90` on pure human prose) and `humanizer_score ~ 0.000`. If a specific `windows[]` segment flips to `AI-Assisted` or `AI-Generated`, check the diff on that exact window—an LLM-written sentence or glue paragraph likely crept in.
- **Short-text & entity-confounder caveat (`50–249` words):** Single-window short texts sit closer to the decision boundary and remain sensitive to post-2022 temporal/entity shortcuts (public Pangram 4.2 ablations showed replacing `"Claude"` → `"Chrome"` flipped a 206-word post from `100% AI` to `100% Human`, and replacing `"Grammarly"` → `"Claude"` flipped archived 2017/2021 human posts toward `AI`). If a genuinely human-written `< 250`-word AI/dev snippet or abstract gets flagged, audit it inside its full `500+`-word section or run an entity-swap sensitivity check before assuming an edit leaked LLM prose.

### Live Validation Reference (Pangram 4.2 Bulk Test)

| Case | Words | Pangram Verdict | `Human` | `AI-Ast` | `AI` | `humanizer_score` |
|---|---:|---|---:|---:|---:|---:|
| Raw LLM README (`CacheLite`) | 159 | AI | 0.0000 | 0.0000 | 1.0000 | `0.00014` |
| Mode A Anti-Slop (delete > rewrite) | 81 (-49%) | AI | 0.0000 | 0.0000 | 1.0000 | `0.00068` |
| Raw Human Draft (`heapq` + 3 typos) | 225 | **Human** | **1.0000** | 0.0000 | 0.0000 | `0.00000` |
| Mode B Min-Diff Copy-Edit (typos + fence) | 227 | **Human** | **1.0000** | 0.0000 | 0.0000 | `0.00000` |
| Mode B Violation ("nice LLM polish") | 235 | **Mixed (AI-Ast)** | **0.0000** | **1.0000** | 0.0000 | `0.00230` |
| Real Author Blog EN Raw | 716 | **Human** | **1.0000** | 0.0000 | 0.0000 | `0.00000` |
| Real Author Blog EN — Mode B Typos + Grammar Clean | 707 | **Human** | **1.0000** | 0.0000 | 0.0000 | `0.00000` |
| Real Author Blog TR Raw / Mode B | 605 / 608 | **Human** | **1.0000** | 0.0000 | 0.0000 | `0.00000` |

---

## 5. Quick Pre-Publish Checklist

- [ ] First two sentences state what the project/post is and why it exists (no generic throat-clearing).
- [ ] Every claim is backed by an exact number, file path, flag, or command output.
- [ ] Zero lexical synonym-swaps on intact LLM sentence skeletons.
- [ ] Zero participial tails, nominalizations, negative parallelisms, or abstract triads.
- [ ] Known limitations/failure modes stated plainly.
- [ ] In Mode B: author's raw syntax, contractions, repetition, and paragraph asymmetry preserved (`< 15%` token diff).
- [ ] Appropriate AI-use disclosure included when required by the target venue.
