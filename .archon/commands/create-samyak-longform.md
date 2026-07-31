---
description: (Re)produce the fixed Samyak 1920x1080 long-form video from templates/long-form/samyak with fixed script, Kokoro TTS, and real transcript-anchored chapter timing
argument-hint: (no arguments — reads slug/title from $parse-input.output)
---

# Create Samyak Longform

**Workflow ID**: $WORKFLOW_ID
**Artifacts directory**: $ARTIFACTS_DIR

---

## Inputs (from upstream nodes)

The `parse-input` bash node has already produced fixed values — there is no
topic to parse for this video, only a slug and title constant. Access via
dot notation:

- **Slug**: `$parse-input.output.slug` (always `samyak-financial-reconciliation`)
- **Title**: `$parse-input.output.title` (always `Samyak — Financial Reconciliation, Done Right`)

The `precheck` bash node has already confirmed that `templates/long-form/samyak/`
exists. It does NOT guarantee `videos/$parse-input.output.slug/` is absent —
unlike the shorts workflows, this directory is expected to already exist on
disk on any machine that has produced this video before (it's gitignored,
not tracked). Check for it yourself at the start of Step 2 below and ask the
user how they want to proceed if it's present.

Echo the inputs in your first message so the user sees what's being (re)built.

---

## Mission

(Re)produce the Samyak long-form video at
`videos/$parse-input.output.slug/` in the Samyak dark-panel aesthetic
(near-black `#05070A` + orange `#F0731A` accent, pulled from the real
`arkabera2004/samyak` codebase). Narration is the **fixed, already-final
script** — there is no research step and no narration-drafting step. The
composition (`index.html`, 9 chapter phases) is also already fully built in
the template; this run's job is to regenerate real audio + real chapter
timings against it and confirm it still lints/inspects clean, not to author
new visual content.

**You MUST NOT auto-render.** The user always triggers `npx hyperframes render`
manually, and the ffmpeg bookend-assembly step is also always manual. Stop
at preview.

**You MUST NOT rewrite the script.** `script.txt`'s narration text is fixed
content supplied by the user, not a draft to improve. The only edits allowed
are TTS-pronunciation synonym swaps for genuine mispronunciation risk (see
the playbook's pronunciation step) — never content changes.

**You MUST NOT modify `templates/long-form/samyak/` itself.** Only edit the
copy under `videos/$parse-input.output.slug/`.

---

## Authoritative Playbook

The end-to-end recipe lives at
[`.claude/skills/diy-yt-creator/new-samyak-longform.md`](../../.claude/skills/diy-yt-creator/new-samyak-longform.md).
**Read it now, in full.** It documents the actual sequence that produced
this video the first time (Tasks 2-11 of the `2026-07-31-samyak-longform`
plan): pronunciation audit, voice sampling, full TTS generation, chapter-
timing computation, the already-built 9-phase composition, lint/inspect,
preview, manual render, and the manual ffmpeg bookend assembly.

---

## Step-by-step

Follow the playbook at `.claude/skills/diy-yt-creator/new-samyak-longform.md`
in order. The parameter substitutions for THIS run:

- Step 1 (slug + title) — already done. Use `$parse-input.output.slug` and
  `$parse-input.output.title`.
- Step 2 (spawn / re-spawn) — if `videos/$parse-input.output.slug/` does not
  exist yet, copy the template:
  ```bash
  cp -r templates/long-form/samyak "videos/$parse-input.output.slug"
  ```
  If it DOES already exist (the common case — see Inputs above), ask the
  user whether to (a) reuse the existing `audio/narration.wav` +
  `transcript.json` + `chapter-*.json` as-is and skip straight to a
  lint/inspect/preview check, or (b) regenerate everything fresh (delete
  and re-copy, then redo TTS + chapter timing). Don't guess — a fresh TTS
  run costs real time and invalidates the existing chapter timings.
- Step 3 (pronunciation audit) — audit `script.txt` per the playbook's
  Step 1 against `.claude/rules/tts-pronunciation.md`; this video's leading
  HTML comment already documents the ERP / SOX 404 / MT940 / CFOs overrides
  applied the first time. Confirm they're still present; don't re-derive
  from scratch.
- Step 4 (voice sampling) — only needed on a fresh run (no existing
  `KOKORO_VOICE` decision to reuse). The prior run picked `af_heart`; if
  `.archon/.env` already has `KOKORO_VOICE=af_heart`, you may skip
  resampling and reuse it — confirm with the user first.
- Step 5 (full TTS) — run:
  ```bash
  python scripts/kokoro-tts.py videos/$parse-input.output.slug
  ```
  No `--shorts` flag — long-form uses `KOKORO_SPEED=1.00`, not
  `KOKORO_SPEED_SHORTS`. Produces `audio/narration.wav` + `transcript.json`.
- Step 6 (chapter timing) — write/reuse
  `videos/$parse-input.output.slug/chapter-openers.json` (9 arrays of each
  chapter's first 2-3 words, exact case/punctuation from `script.txt`), then
  run:
  ```bash
  python scripts/compute_timings_longform.py \
    videos/$parse-input.output.slug \
    videos/$parse-input.output.slug/chapter-openers.json
  ```
  Show the user the 9 computed chapter start times in your interim status
  update so they can spot-check against the prior run's values (documented
  in the playbook).
- Step 7 (composition) — the 9-phase `index.html` is already built (copied
  from the template). You are NOT authoring new visual content on a normal
  re-run — only re-verify it still lints and inspects clean against the
  freshly regenerated transcript/timings. If chapter boundaries drifted
  materially from the prior run (different TTS voice, different speed),
  flag it to the user; do not silently re-time the composition without
  their sign-off.
- Step 8 (uncomment audio) — confirm `<audio id="narration">` is active
  (not commented out) with `src="audio/narration.wav"`,
  `data-start="0"`, and `data-duration` matching the real narration length
  from `transcript.json`. The template ships this commented out (no real
  audio file); the spawned video project must have it live.
- Step 9 (lint) — `npx hyperframes lint videos/$parse-input.output.slug`
  must report 0 errors.
- Step 10 (inspect) —
  `npx hyperframes inspect videos/$parse-input.output.slug` must show no
  layout overflow.
- Step 11 (preview) — run in the background so the studio stays open:
  ```bash
  npx hyperframes preview videos/$parse-input.output.slug
  ```
  Capture the URL it prints.
- Step 12 (report) — see the report format below. Remind the user that
  render and the ffmpeg bookend assembly are both manual next steps, per
  the playbook.

---

## Required outputs

Before declaring the workflow complete, all of the following MUST be true:

- [ ] `videos/$parse-input.output.slug/script.txt` exists, unmodified in
      content (pronunciation-only swaps allowed) from the fixed source.
- [ ] `videos/$parse-input.output.slug/audio/narration.wav` exists and is
      non-empty.
- [ ] `videos/$parse-input.output.slug/transcript.json` exists and contains
      word-level timestamps.
- [ ] `videos/$parse-input.output.slug/chapter-timings.json` exists with 9
      real chapter start times derived from the transcript.
- [ ] `videos/$parse-input.output.slug/index.html` has `<audio
      id="narration">` uncommented and wired to the real narration file.
- [ ] `npx hyperframes lint videos/$parse-input.output.slug` → **0 errors**.
- [ ] `npx hyperframes inspect videos/$parse-input.output.slug` → **no overflow**.
- [ ] `npx hyperframes preview videos/$parse-input.output.slug` was
      launched in the background and the URL was captured.

If any item fails, fix it before reporting.

---

## Artifact write-back

Write a short summary of what was (re)built to
`$ARTIFACTS_DIR/create-samyak-longform-summary.md`. Include:

```markdown
# create-samyak-longform — $parse-input.output.slug

- **Mode**: <fresh spawn | reused existing narration+timings | resampled voice>
- **Voice**: (KOKORO_VOICE from .env)
- **Narration length**: <X.X> s (from transcript)
- **Chapter start times**: <9 values from chapter-timings.json>
- **Preview URL**: http://localhost:<port>
- **Render command** (manual): `npx hyperframes render videos/$parse-input.output.slug -o videos/$parse-input.output.slug/out/$parse-input.output.slug.mp4`
- **Assembly command** (manual, after render): see
  `.claude/skills/diy-yt-creator/new-samyak-longform.md` Step 9 (ffmpeg
  concat of the intro/outro bookend clips with the rendered main content,
  normalized to a common frame rate).
```

---

## Final report to the user

End with one concise message:

```
✅ videos/$parse-input.output.slug/ ready for preview.

- Voice: (KOKORO_VOICE value)
- Narration: <X.X>s across 9 chapters
- Preview: <localhost URL>

Render manually with:
  npx hyperframes render videos/$parse-input.output.slug -o videos/$parse-input.output.slug/out/$parse-input.output.slug.mp4

Then assemble the final deliverable with the ffmpeg bookend concat in
.claude/skills/diy-yt-creator/new-samyak-longform.md Step 9.
```

Stop. Do not render. Do not run the ffmpeg assembly. Do not push. Wait for
the user to iterate or trigger the next manual step themselves.
