# tech-prose-editor

An agent skill for editing technical READMEs, engineering blogs, docs, and release notes, grounded in controlled Pangram 4.2 ablations.

## Install

```bash
npx skills add samliumay/tech-prose-editor
```

Install globally across agents (Claude Code, Codex, Cursor, Antigravity, Copilot):

```bash
npx skills add samliumay/tech-prose-editor -g
```

## Why Two Modes?

Controlled Pangram 4.2 (`pangram-4.2`) ablations showed two practical limits of generic "humanizer" prompts:

1. **Surface synonym-swapping backfires.** Swapping buzzwords or em-dashes on an LLM draft gave `Δ fraction_human = 0.0000` while spiking Pangram's paraphraser detector (`humanizer_score`) **16.2×** (`0.00157 → 0.02549`).
2. **Over-polishing human drafts destroys human signal.** Rewriting a 100% human technical document with LLM headings, `**Bold-lead:**` bullets, and summary glue dropped `fraction_human` from **`1.0000` to `0.0000` (`1.0000 AI-Assisted`)**.

This skill separates the two jobs cleanly:

- **Mode A — Anti-Slop (LLM-drafted READMEs & docs):** Delete filler instead of synonym-swapping (`delete > rewrite`), freeze every number/command/path, and keep `humanizer_score` near zero (`< 0.002`). Honest about scope: improves reader clarity, not detector evasion.
- **Mode B — Author-Seeded Minimum-Diff Copy-Edit (blogs & notes):** Author writes the raw draft first. The agent fixes only typos, grammar, broken formatting, and factual drift while preserving original structure, bullet style, and voice (`1.0000 Human`, `humanizer_score = 0.00000` verified on real English and Turkish engineering posts).

## Live Pangram 4.2 Verification

| Case | Words | Verdict | Human | AI-Assisted | AI | `humanizer_score` |
|---|---:|---|---:|---:|---:|---:|
| Raw LLM README (`CacheLite`) | 159 | AI | 0.0000 | 0.0000 | 1.0000 | `0.00014` |
| Mode A Anti-Slop (`delete > rewrite`) | 81 (-49%) | AI | 0.0000 | 0.0000 | 1.0000 | `0.00068` |
| Raw Human Doc (`heapq` + 3 typos) | 225 | Human | 1.0000 | 0.0000 | 0.0000 | `0.00000` |
| Mode B Min-Diff Copy-Edit | 227 | Human | 1.0000 | 0.0000 | 0.0000 | `0.00000` |
| Mode B Violation ("nice LLM polish") | 235 | Mixed | 0.0000 | 1.0000 | 0.0000 | `0.00230` |
| Real Author Blog EN (Raw → Mode B Grammar Clean) | 716 → 707 | Human | 1.0000 | 0.0000 | 0.0000 | `0.00000` |
| Real Author Blog TR (Raw → Mode B Typo Fix) | 605 → 608 | Human | 1.0000 | 0.0000 | 0.0000 | `0.00000` |

## Optional Pangram 4.2 Audit CLI

Bundled zero-dependency Python 3 script at `skills/tech-prose-editor/scripts/pangram_audit.py` (reads `PANGRAM_API_KEY` from the environment only):

```bash
PANGRAM_API_KEY="..." python3 skills/tech-prose-editor/scripts/pangram_audit.py bulk before.md after.md
```

## License

MIT — see [LICENSE](LICENSE). Style editing never replaces transparent AI-use disclosure where required by a venue.
