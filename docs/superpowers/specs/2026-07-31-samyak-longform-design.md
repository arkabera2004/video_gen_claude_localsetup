# Samyak long-form video — design spec

Date: 2026-07-31

## Goal

Produce one ~5-minute 1920×1080 YouTube video for **Samyak**
(github.com/arkabera2004/samyak, an AI-powered financial reconciliation
platform), narrating a fully-supplied script (provided verbatim by the user
in this conversation — not researched or drafted by the agent). Two existing
1920×1080 stinger clips (`generic_vids/`) bookend the generated content.

This is the first long-form video this repo has produced. Everything shipped
so far (`templates/shorts/*`) targets ~20–30s vertical Shorts on a fixed
4-phase rhythm. That machinery does not fit a ~295s narrated product demo, so
this spec adds a parallel long-form path rather than forcing the content into
the shorts pipeline.

## Inputs (already fixed, not decisions for the plan)

- **Script**: supplied in full by the user, already segmented with act
  timestamps: Hook (0:00) → Introduction (0:35) → Data Ingestion (0:55) → AI
  Matching Engine (1:35) → Exception Intelligence (2:20) → AI Copilot &
  Workflow (2:58) → Audit & Governance (3:30) → Financial Close (3:55) →
  Closing (4:30). Total narration ≈ 4:55–5:00.
- **Brand source of truth**: `arkabera2004/samyak` repo, specifically
  `frontend/tailwind.config.js` and `frontend/src/index.css` (pulled via
  `gh api` during brainstorming — see palette below) and the SVG assets at
  `frontend/src/assets/samyak-logo-dark.svg`, `samyak-logo-light.svg`,
  `samyak-favicon.svg`.
- **Bookend clips**: `generic_vids/RemovedWayam_AI_graphic_rotating_1080p_*.mp4`
  (intro, rotating logo stinger) and
  `generic_vids/Animation_of_'THANK_YOU'_graphic_*.mp4` (outro). Both
  1920×1080, h264/aac, 24fps, 4.0s, effectively silent (-91dB — noise floor,
  no usable audio). These are pre-rendered and are NOT rebuilt in HyperFrames;
  they are concatenated onto the rendered output as a post-process.

## Palette (from the real Samyak codebase)

```
--bg:          #05070A   (--color-page, dark theme)
--panel:       #0D1117   (--color-panel)
--panel-light: #131A24   (--color-panel-light)
--border:      #1F2937   (--color-border)
--text-1:      #F1F5F9   (--color-text-primary)
--text-2:      #94A3B8   (--color-text-secondary)
--text-muted:  #64748B   (--color-text-muted)

--accent:       #F0731A
--accent-light: #FA8D23
--accent-dark:  #DC440C
--danger:       #f43f5e
--warn:         #f59e0b
--ok:           #22c55e
--info-blue:    #38bdf8
--purple:       #a855f7
```

Hero gradient: `--accent-light → --accent` (matches the product's own accent
ramp). Fonts: `Inter` (sans, headings/body — matches the shipped shorts
templates) + `JetBrains Mono` (mono — matches Samyak's own
`fontFamily.mono` choice for data/labels/technical strings).

## Architecture

### New long-form template family

```
templates/long-form/samyak/
├── index.html              ← 1920×1080 root composition, 9 chapter divs
├── meta.json, hyperframes.json
├── DESIGN.md, README.md, PRONUNCIATION.md
└── assets/
    ├── samyak-logo-dark.svg
    ├── samyak-favicon.svg
    └── (any chapter-specific SVG/icon assets built during implementation)
```

This is the first entry under `templates/long-form/` — no sibling exists yet.
Unlike the shorts templates (`classic`/`archon`/`anthropic`, designed to be
cloned per-brand), this one is purpose-built for Samyak and is not required
to be brand-swappable — no "YOUR BRAND" placeholder pass needed.

### New Archon workflow

- `.archon/workflows/create-samyak-longform.yaml` — same 3-node shape as the
  shorts workflows (`parse-input` → `precheck` → `create-short`), but
  `parse-input` does NOT synthesize a topic/duration from a short phrase —
  the topic, slug, and full script are fixed inputs for this one-off video.
  Simplify `parse-input` to just derive `{slug, title}` and pass the script
  through unmodified rather than reusing the shorts stopword/slug-guessing
  logic against a one-line topic string.
- `.archon/commands/create-samyak-longform.md` — mirrors the shorts command
  files, delegates to the new playbook.

### New playbook

`.claude/skills/diy-yt-creator/new-samyak-longform.md`, adapted from
`new-anthropic-short.md`'s shape but with these differences:

- **No research step** — script is supplied, not derived from web research.
- **No narration drafting step** — script is final text, not to be rewritten
  (only the heteronym/pronunciation audit from `tts-pronunciation.md` runs
  against it, and only synonym-swaps for genuine mispronunciation risk, not
  content edits).
- **Voice sampling step** (new) — before generating full narration, render
  the Hook line ("Every month, finance teams race against the clock...")
  through 2–3 candidate Kokoro voices (e.g. `am_michael`, `am_onyx`,
  `af_heart`), present the samples, let the user pick, then set
  `KOKORO_VOICE` for the full run.
- **Chapter-timing step** — after full TTS, derive 9 chapter start times from
  the transcript's word timestamps at each chapter's first spoken word
  (matching the script's own act breaks), not from a fixed shorts formula.
- **Composition-build step** — build `videos/samyak-financial-reconciliation/index.html`
  chapter-by-chapter (9 phases), applying `visual-pacing-5s.md` and
  `step-by-step-reveal.md` as-is; `shorts-typography.md` does NOT apply
  (that rule is explicitly scoped to 1080×1920 vertical canvases).
- **No thumbnail-hold final frame** — `shorts-thumbnail-final-frame.md` is
  explicitly scoped to vertical Shorts; long-form has no such requirement.
  The Closing chapter just needs a clean hold before handing off to the
  external THANK YOU stinger.
- **Assembly step** (new, final) — after manual `npx hyperframes render`,
  run the ffmpeg concat described below to produce the final deliverable.

### Timing script

`scripts/compute_timings.py` is shorts-specific (assumes a 4-phase rhythm).
For this video, add either a `--longform` mode to the same script or a
sibling `scripts/compute_timings_longform.py` that:

- Reads `transcript.json` (same `{word, start, end}` shape Kokoro/ElevenLabs
  both produce).
- Locates each of the 9 chapter-opening phrases in the word stream (matched
  against the known first few words of each script section) to derive real
  chapter boundaries instead of computing them from a duration formula.
- Emits the same kind of constants block (`T1..T9` or a `CHAPTERS` array)
  that `index.html`'s GSAP timeline consumes, mirroring the existing
  `T1/T2/T3` + `P2/P3/P4` pattern conceptually but sized for 9 chapters.

### Chapter → visual content mapping

| # | Chapter | Window (script) | Visual anchor |
|---|---|---|---|
| 1 | Hook | 0:00–0:35 | Dark cold-open, tense typographic reveal of the core problem statement, ending on the "control / transparency / auditability" triad |
| 2 | Introduction | 0:35–0:55 | Samyak logo lock-up + one-line platform positioning |
| 3 | Data Ingestion | 0:55–1:35 | Source icon row (GL / AR / Payroll / Consolidation) + SWIFT MT940 bank-statement parse + receipt-photo → AI-extraction-with-confidence-score mockup |
| 4 | AI Matching Engine | 1:35–2:20 | 3-tier vertical diagram: L1 Deterministic → L2 Fuzzy/Netting → L3 Intercompany, each tier revealing its own sub-points in step-by-step fashion |
| 5 | Exception Intelligence | 2:20–2:58 | Priority-sorted exception card queue (impact/risk badges), one card expanding to show AI reasoning (checked / matched / failed / why) |
| 6 | AI Copilot & Workflow | 2:58–3:30 | Approval routing diagram (Treasury/Controllers/Leadership) + a copilot chat mockup answering one of the three sample questions from the script |
| 7 | Audit & Governance | 3:30–3:55 | Immutable audit-log timeline (who/what/why per entry) building into a "SOX 404 evidence package — generated in seconds" receipt |
| 8 | Financial Close | 3:55–4:30 | Live close dashboard mockup: match rate, exception trend, value-at-risk, progress-vs-prior-cycle tiles |
| 9 | Closing | 4:30–end | Samyak wordmark + "Right. Complete. Correct." tagline, held clean before handoff to the external THANK YOU clip |

Exact per-chapter GSAP/element details are implementation decisions, not
spec-level — the playbook and the implementer follow the pacing rules
(`visual-pacing-5s.md`, `step-by-step-reveal.md`) at build time.

### Assembly (ffmpeg concat)

```bash
ffmpeg -y \
  -i "generic_vids/RemovedWayam_AI_graphic_rotating_1080p_..._gwr_video_mvp.mp4" \
  -i "videos/samyak-financial-reconciliation/out/samyak-financial-reconciliation.mp4" \
  -i "generic_vids/Animation_of_'THANK_YOU'_graphic_..._gwr_video_mvp.mp4" \
  -filter_complex "[0:v][0:a][1:v][1:a][2:v][2:a]concat=n=3:v=1:a=1[v][a]" \
  -map "[v]" -map "[a]" -c:v libx264 -preset slow -crf 18 -c:a aac -b:a 192k \
  -movflags +faststart \
  "videos/samyak-financial-reconciliation/out/samyak-financial-reconciliation-final.mp4"
```

All three inputs are already 1920×1080 h264/aac — no scaling/reencode
mismatches expected, but the implementer should verify frame rate matches
(bookends are 24fps; HyperFrames render fps must be confirmed to also be
24fps or the filter needs an `fps`/`scale` normalization stage first).

## Setup required (environment, not code)

1. Install the `archon` binary (`curl -fsSL https://archon.diy/install | bash`)
   and point `CLAUDE_BIN_PATH` at the existing Claude Code binary
   (`/opt/homebrew/bin/claude`).
2. Python is currently 3.9.6 system-wide; Kokoro/this repo requires ≥3.10.
   Create a venv with a newer Python (via `brew install python@3.12` or
   similar) — do not fight the system Python.
3. `pip install kokoro python-dotenv soundfile numpy` inside that venv.
4. `brew install espeak` (espeak-ng, required for Kokoro phoneme conversion).
5. `cp .env.example .archon/.env`, fill in `KOKORO_VOICE` (after the sampling
   step picks one) and `KOKORO_LANG_CODE=a`.
6. Verify `node` (already ≥22 ✓), `ffmpeg` (✓), `jq` (✓), `bun` (✓) — already
   present on this machine.

## Explicitly out of scope

- No brand-swappable long-form template system (that's a bigger future ask,
  not needed for a single one-off Samyak video).
- No re-derivation or rewriting of the user's script content — only
  pronunciation-safety edits.
- No attempt to rebuild the two bookend clips inside HyperFrames — they are
  used as-is via ffmpeg concat.
- No changes to the existing shorts templates, workflows, or playbooks.
