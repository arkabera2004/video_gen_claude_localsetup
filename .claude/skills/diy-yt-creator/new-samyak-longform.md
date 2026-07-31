# new-samyak-longform — Playbook

End-to-end pipeline that (re)produces the fixed Samyak long-form video — a
~5-minute, 1920×1080 narrated product demo for **Samyak**
(github.com/arkabera2004/samyak, an AI-powered financial reconciliation
platform) — from `templates/long-form/samyak/`. Zero manual steps except
render and final assembly; ends at preview.

This is the **first and only** long-form playbook in this repo. Unlike
`new-anthropic-short.md` / `new-archon-short.md` / `new-classic-short.md`
(topic-driven, brand-swappable, reused for infinitely many videos), this
playbook documents a **one-off video's** reproducible process — it exists so
the video can be regenerated if a future dependency upgrade breaks the
render, not because more videos will be spawned from
`templates/long-form/samyak/`. There is deliberately:

- **NO research step.** The script was supplied in full by the user, already
  segmented into 9 timestamped chapters. Nothing here is researched or
  fact-checked from the web.
- **NO narration-drafting step.** The script text is final. The only
  permitted edit is a TTS-pronunciation synonym swap for genuine
  mispronunciation risk (never a content rewrite) — see Step 1.

The composition (`index.html`, 9 chapter phases, ~310s) is already fully
built inside the template — this playbook's composition-related steps are
about *reproducing real audio + real timing against it*, not authoring new
visuals from scratch. If you're rebuilding the composition itself from a
blank template, see the "Composition build (reference)" section near the
bottom, which documents the process Tasks 7-10 of the originating plan
actually used.

## Inputs

There are no user-supplied inputs beyond confirming intent — slug and title
are fixed constants (`samyak-financial-reconciliation` /
`Samyak — Financial Reconciliation, Done Right`). If invoked outside the
`create-samyak-longform` Archon workflow, treat those two values as given.

## Outputs

A previewable HyperFrames project at
`videos/samyak-financial-reconciliation/` with:

- `script.txt` — the fixed narration script (pronunciation overrides
  documented in its leading HTML comment)
- `audio/narration.wav` — Kokoro TTS narration (`af_heart` voice,
  `KOKORO_SPEED=1.00`)
- `transcript.json` — word-level timestamps from Kokoro
- `chapter-openers.json` — the 9 chapter-opener word arrays used to derive
  real chapter boundaries
- `chapter-timings.json` — 9 real chapter start times computed from
  `transcript.json`
- `index.html` — the 9-phase composition, `<audio id="narration">` live
- Preview studio open in the browser at the URL printed by
  `hyperframes preview`

The user renders and assembles the final deliverable themselves (Steps 8-9).

---

## Steps

### 1. Pronunciation audit

Audit `script.txt` against `.claude/rules/tts-pronunciation.md` — both the
"Heteronyms" table and the "Acronym vs Word" decision tree. This video's
script is a dense financial/technical narration (ERP, SOX 404, MT940, CFOs,
and similar tokens appear repeatedly), so this step matters more than on a
typical 70-word short.

Document every override decision as a leading HTML comment at the top of
`script.txt` (stripped before the TTS call, same convention as the shorts
playbooks):

```html
<!-- TTS pronunciation overrides for this video:
     - ERP: "E R P" (true initialism)
     - SOX 404: "sox four oh four" (spoken form, not S O X)
     - MT940: "M T nine forty" (bank-statement format code)
     - CFOs: "C F Os" (plural initialism)
-->
```

On a re-run against an unchanged script, confirm these overrides are still
present rather than re-deriving from scratch — this audit was already done
once (Task 2 of the originating plan) and the decisions are stable.

### 2. Spawn (or re-spawn) the project

```bash
cp -r templates/long-form/samyak videos/samyak-financial-reconciliation
```

PowerShell: `Copy-Item -Recurse templates/long-form/samyak videos/samyak-financial-reconciliation`

Because `videos/**` is gitignored repo-wide, this directory is **expected to
already exist** on any machine that has produced this video before (Task 11
built it once, untracked). Before copying, check:

```bash
ls videos/samyak-financial-reconciliation 2>/dev/null && echo "already exists"
```

If it already exists, do NOT blindly overwrite. Ask the user whether they
want:

- **(a) Reuse** — keep the existing `audio/narration.wav`, `transcript.json`,
  `chapter-*.json` as-is; skip to Step 7 (lint/inspect/preview) as a
  sanity check.
- **(b) Fresh rebuild** — delete `videos/samyak-financial-reconciliation/`
  and re-copy from the template, then redo TTS (Step 3) and chapter timing
  (Step 4) from scratch. Needed if the TTS voice, Kokoro version, or the
  template's `index.html` changed since the last run.

Verify the copy (fresh case): `index.html`, `meta.json`, `hyperframes.json`,
`audio/`, `assets/` all present. `<audio id="narration">` will be commented
out in the fresh copy — that's expected (see Step 6).

### 3. Voice sampling (fresh runs only)

Skip this step entirely if reusing an existing `KOKORO_VOICE` decision (the
prior run picked `af_heart`, set in `.archon/.env`). Only run this on a
truly fresh setup with no prior voice decision.

`scripts/kokoro-tts.py` operates on a project directory's `script.txt`, not
a raw string, so sampling means generating the Hook line inside a disposable
sample project per candidate voice, e.g.:

```bash
for v in am_michael am_onyx af_heart; do
  mkdir -p "/tmp/samyak-voice-sample-$v/audio"
  echo "Every month, finance teams race against the clock..." \
    > "/tmp/samyak-voice-sample-$v/script.txt"
  python scripts/kokoro-tts.py "/tmp/samyak-voice-sample-$v" --voice "$v"
done
```

Send the resulting `audio/narration.wav` from each sample directory to the
user, let them pick, then set `KOKORO_VOICE=<their pick>` in
`.archon/.env`. Clean up the sample directories afterward (they're outside
`videos/`, not part of the deliverable). The originating run picked
`af_heart`.

### 4. Full narration generation

```bash
python scripts/kokoro-tts.py videos/samyak-financial-reconciliation
```

**No `--shorts` flag.** Long-form uses `KOKORO_SPEED=1.00` from `.env`, not
`KOKORO_SPEED_SHORTS` (which is tuned for the faster shorts cadence and
would rush a 5-minute narrated demo). Produces
`audio/narration.wav` + `transcript.json`. The originating run produced a
308.05s narration, 644 words.

### 5. Chapter-timing computation

Write `videos/samyak-financial-reconciliation/chapter-openers.json` — a
JSON array of 9 arrays, each the first 2-3 words of a chapter exactly as
they appear in `script.txt` (exact case and punctuation matter — the
matcher does literal substring matching against the transcript's word
stream, normalized for punctuation/case but not paraphrased):

```json
[
  ["Every", "month,", "finance"],
  ["Samyak", "is", "an"],
  ["...", "..."],
  ...
]
```

One array per chapter, in the same order as the script's 9 acts (Hook →
Introduction → Data Ingestion → AI Matching Engine → Exception Intelligence
→ AI Copilot & Workflow → Audit & Governance → Financial Close → Closing).

Then run:

```bash
python scripts/compute_timings_longform.py \
  videos/samyak-financial-reconciliation \
  videos/samyak-financial-reconciliation/chapter-openers.json
```

This locates each opener phrase in `transcript.json`'s word stream (search
resumes after each match so repeated words like "Samyak" across chapters
don't false-match an earlier occurrence) and writes 9 real chapter start
times to `chapter-timings.json`. The originating run's boundaries (seconds):
`0.3, 34.1, 55.6, 99.1, 145.6, 189.1, 218.9, 247.0, 283.4`.

On a re-run with the same script and voice, expect these numbers to match
closely (small drift only if Kokoro's model version changed). Materially
different boundaries mean something upstream changed — flag to the user
before proceeding rather than silently re-timing the composition.

**If chapter-boundary detection raises**: `find_chapter_boundaries` raises a
`ValueError` naming the chapter number and the exact opener phrase it
couldn't find (e.g. a future Kokoro/TTS version tokenizes a word
differently than `chapter-openers.json` expects — contractions, hyphenation,
or number formatting can all shift). To recover:

1. Read the error message for the chapter number and missing phrase.
2. Open `videos/samyak-financial-reconciliation/transcript.json` and look
   around the word index right after the *previous* chapter's successfully
   found boundary (the search resumes from there, so the real occurrence
   must be shortly after it).
3. Find the actual wording Kokoro produced for that spot — it may differ
   in capitalization, punctuation, or word-splitting from what
   `chapter-openers.json` expects.
4. Edit the corresponding entry in `chapter-openers.json` to match the real
   transcript wording, then re-run `scripts/compute_timings_longform.py`.

### 6. Wire the audio element

The template ships `<audio id="narration">` **commented out** (it has no
real audio file — only the spawned video project does). In
`videos/samyak-financial-reconciliation/index.html`, uncomment it and
confirm:

- `src="audio/narration.wav"`
- `data-start="0"`
- `data-duration` matches the real narration length from
  `transcript.json` (the originating run used `309.55`, covering the full
  "Right. Complete. Correct." tagline close in Phase 9 beyond the last
  chapter boundary)

### 7. Lint, inspect, preview

```bash
npx hyperframes lint videos/samyak-financial-reconciliation
npx hyperframes inspect videos/samyak-financial-reconciliation
```

Both must report clean (0 errors; the originating build has 3 pre-existing
structural warnings that are expected, not regressions — compare against
the count if this is a re-run). If chapter timings shifted materially in
Step 5, re-check `visual-pacing-5s.md` gaps (max 5.0s between visual beats)
and `step-by-step-reveal.md` spacing across all 9 phases — the entrance
times inside `index.html` are anchored to the ORIGINAL run's word
timestamps and could drift out of sync with new ones. Do not silently
re-time entrances without flagging the delta to the user first.

Then preview in the background:

```bash
npx hyperframes preview videos/samyak-financial-reconciliation
```

Capture the printed URL and report it to the user.

### 8. Manual render

**Not automated. The user (or an explicit follow-up instruction) triggers
this.**

```bash
npx hyperframes render videos/samyak-financial-reconciliation \
  -o videos/samyak-financial-reconciliation/out/samyak-financial-reconciliation.mp4
```

Takes roughly 5-6 minutes for ~310s of 1920×1080 content (the originating
render: 5m9.6s, 30fps default output, 17MB).

**Frame-rate gotcha**: HyperFrames renders at 30fps by default. The two
bookend clips used in Step 9 are 24fps. They will NOT match unless
normalized — this is not a hypothetical, it's what actually happened on the
originating run. Step 9 below always applies an `fps=24` filter to every
input for this reason; don't skip it assuming the rates already match.

### 9. Manual ffmpeg bookend assembly

**Not automated. Also always manual**, per this repo's "render is always
manual" convention extended to the one post-render step this video has that
shorts don't.

Concatenate the intro stinger + rendered main content + outro stinger, all
normalized to a common 24fps (the main render's default 30fps does not
match the bookends' native 24fps — always apply the filter, don't assume):

```bash
ffmpeg -y \
  -i "generic_vids/RemovedWayam_AI_graphic_rotating_1080p_202607250050 (1)_gwr_video_mvp.mp4" \
  -i "videos/samyak-financial-reconciliation/out/samyak-financial-reconciliation.mp4" \
  -i "generic_vids/Animation_of_'THANK_YOU'_graphic_202607251948 (1)_gwr_video_mvp.mp4" \
  -filter_complex "[0:v]fps=24[v0];[1:v]fps=24[v1];[2:v]fps=24[v2]; \
                    [v0][0:a][v1][1:a][v2][2:a]concat=n=3:v=1:a=1[v][a]" \
  -map "[v]" -map "[a]" -c:v libx264 -preset slow -crf 18 -c:a aac -b:a 192k \
  -movflags +faststart \
  "videos/samyak-financial-reconciliation/out/samyak-financial-reconciliation-final.mp4"
```

Both bookend clips (`generic_vids/`) are pre-rendered, 1920×1080, h264/aac,
24fps, 4.0s each, effectively silent (-91dB noise floor — no usable audio to
preserve). They are NOT rebuilt in HyperFrames; this concat is the only
place they enter the pipeline.

Verify the output before declaring done:

```bash
ffprobe -v error -show_entries stream=width,height,r_frame_rate,codec_name \
        -show_entries format=duration \
        videos/samyak-financial-reconciliation/out/samyak-financial-reconciliation-final.mp4
```

Expect: 1920×1080, 24fps, h264/aac, duration ≈ intro (4.0s) + main render
length + outro (4.0s). The originating run: 317.6s total (4.0 + ~309.6 +
4.0).

### 10. Report

End with a concise message covering: preview URL, narration length, the 9
chapter start times, the manual render command, and the manual ffmpeg
assembly command (Steps 8-9 above) as the two remaining user-triggered
steps. Do not render or assemble automatically — stop at preview unless the
user explicitly asks for the later steps in the same request.

---

## Composition build (reference — only relevant if rebuilding index.html from a blank template)

This section documents how Tasks 7-10 of the originating plan actually built
the 9-phase `templates/long-form/samyak/index.html` composition, for the
rare case where the composition itself needs to be rebuilt (not just
re-timed against fresh audio). Under normal operation (Steps 1-9 above) this
work is already done and should not be repeated.

- **Structure**: 9 chapter phases (`#phase1`..`#phase9`), each wrapped in a
  `.phase-fx` wrapper pattern, matching the chapter → visual content mapping
  in `docs/superpowers/specs/2026-07-31-samyak-longform-design.md`:

  | # | Chapter | Visual anchor |
  |---|---|---|
  | 1 | Hook | Dark cold-open, tense typographic reveal ending on control / transparency / auditability triad |
  | 2 | Introduction | Samyak logo lock-up + one-line platform positioning |
  | 3 | Data Ingestion | Source icon row (GL / AR / Payroll / Consolidation) + SWIFT MT940 parse + receipt-photo AI-extraction mockup |
  | 4 | AI Matching Engine | 3-tier vertical diagram (L1 Deterministic → L2 Fuzzy/Netting → L3 Intercompany), step-by-step sub-points |
  | 5 | Exception Intelligence | Priority-sorted exception card queue, one card expanding to AI reasoning |
  | 6 | AI Copilot & Workflow | Approval routing diagram + copilot chat mockup |
  | 7 | Audit & Governance | Immutable audit-log timeline building into a SOX 404 evidence-package receipt |
  | 8 | Financial Close | Live close dashboard mockup (match rate, exception trend, value-at-risk, progress tiles) |
  | 9 | Closing | Samyak wordmark + "Right. Complete. Correct." tagline, held clean before handoff to the external THANK YOU clip |

- **Motion**: transform-only (no layout-thrashing animation), `tl.set()` +
  `tl.to()` reveals per `step-by-step-reveal.md` (never `tl.from()` —
  visibility leak on long compositions), hard-kill `tl.set()` at every phase
  boundary so no element bleeds into the next phase.
- **Narration anchoring**: every entrance timed to real `transcript.json`
  word timestamps, within ~1-1.5s of the spoken word — even when that meant
  spacing enumerated items closer than the shorts-oriented 3.0s floor in
  `step-by-step-reveal.md`. Long-form narration paces items faster than a
  30s short; the transcript timestamp is the ground truth, not a fixed
  spacing formula.
- **Crossfades**: same-slot element handoffs verified to have zero
  simultaneous-high-opacity windows (independently recompute opacity at
  several sample points across the handoff if unsure).
- **Layout collapse**: elements that vacate a normal-flow slot must collapse
  height/padding/margin, not just fade opacity to 0 — a faded-but-still-
  laid-out element leaves a visible gap before the next element enters.
- **Rules that do NOT apply to this template**: `shorts-typography.md` (that
  rule's minimums are scoped to 1080×1920 vertical canvases only —
  1920×1080 long-form renders at a larger effective scale, smaller body text
  24-28px is fine) and `shorts-thumbnail-final-frame.md` (scoped to vertical
  Shorts; long-form has no thumbnail-hold requirement — Phase 9 just needs a
  clean static hold before the external THANK YOU stinger takes over).
- **Rules that DO apply unchanged**: `visual-pacing-5s.md` (max 5.0s between
  visible beats, checked per-phase) and `step-by-step-reveal.md` (enumerated
  lists reveal one beat at a time).
- Run `npx hyperframes lint` / `inspect` after every phase pair (not just at
  the end) — catching a wiring or overflow defect one phase-pair later is
  much cheaper than debugging it across all 9 at once.
