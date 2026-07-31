# Samyak Long-Form Video Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Produce the finished ~5-minute 1920×1080 Samyak product video: a new long-form HyperFrames template + workflow + playbook, narrated with the user's supplied script via Kokoro TTS, bookended by the two existing stinger clips via ffmpeg concat.

**Architecture:** A new `templates/long-form/samyak/` composition (9 GSAP-timed chapter phases on a 1920×1080 canvas) drives `videos/samyak-financial-reconciliation/`. Narration is generated once via `scripts/kokoro-tts.py` from a hand-authored `script.txt` (9 blank-line-separated chapter blocks). A new `scripts/compute_timings_longform.py` derives real chapter boundaries from the resulting `transcript.json`. A new Archon workflow/command/playbook triple (`create-samyak-longform`) documents the reproducible path, mirroring the existing shorts workflows' shape. Final deliverable is produced by `npx hyperframes render` + one `ffmpeg concat` step.

**Tech Stack:** HyperFrames (HTML/GSAP), Kokoro TTS (Python), Archon workflow harness, ffmpeg, bun/Node tooling already in the repo.

## Global Constraints

- Python ≥3.10 required for Kokoro (system Python is 3.9.6 — must use a venv with a newer interpreter).
- Kokoro output: 24kHz mono PCM `narration.wav` + flat-array `transcript.json` (`{word, start, end}`), per `scripts/kokoro-tts.py`'s documented contract.
- Kokoro does not process SSML `<break>` tags — phase/chapter boundaries come from **blank-line splits** in `script.txt`, each rendered as a separate Kokoro pass and stitched with `PHASE_BREAK_SECONDS = 0.4` (`scripts/kokoro-tts.py`).
- Palette (from the real Samyak repo, verbatim): `--bg:#05070A`, `--panel:#0D1117`, `--panel-light:#131A24`, `--border:#1F2937`, `--text-1:#F1F5F9`, `--text-2:#94A3B8`, `--text-muted:#64748B`, `--accent:#F0731A`, `--accent-light:#FA8D23`, `--accent-dark:#DC440C`, `--danger:#f43f5e`, `--warn:#f59e0b`, `--ok:#22c55e`, `--info-blue:#38bdf8`, `--purple:#a855f7`. Hero gradient: `--accent-light → --accent`.
- Fonts: `Inter` (sans) + `JetBrains Mono` (mono) — matches both the shipped shorts templates and Samyak's own product.
- `shorts-typography.md` does NOT apply (long-form, 1920×1080). `shorts-thumbnail-final-frame.md` does NOT apply (long-form). `visual-pacing-5s.md` and `step-by-step-reveal.md` DO apply as-is.
- `npx hyperframes lint` must be clean before any task involving `index.html` is considered done.
- Render is always manual (`npx hyperframes render`) — never auto-triggered by a task.
- Bookend clips (do not modify, do not rebuild in HyperFrames): `generic_vids/RemovedWayam_AI_graphic_rotating_1080p_202607250050 (1)_gwr_video_mvp.mp4` (intro) and `generic_vids/Animation_of_'THANK_YOU'_graphic_202607251948 (1)_gwr_video_mvp.mp4` (outro). Both 1920×1080, h264/aac, 24fps, 4.000s, effectively silent.
- Slug for the output video: `samyak-financial-reconciliation`.

---

### Task 1: System dependencies — Archon, Python venv, Kokoro, espeak

**Files:**
- Modify: `~/.zshrc` (append `CLAUDE_BIN_PATH` export)
- Create: `.venv/` (project-local Python 3.10+ virtualenv)
- Create: `.archon/.env` (from `.env.example`)

**Interfaces:**
- Produces: a working `archon` CLI on PATH, a `.venv` with `kokoro`, `python-dotenv`, `soundfile`, `numpy` importable, `espeak-ng` on PATH, `.archon/.env` present with `KOKORO_LANG_CODE=a` set (voice picked in Task 3).

- [ ] **Step 1: Install a Python ≥3.10 interpreter and create the project venv**

```bash
brew install python@3.12
cd "/Users/arkabera/Desktop/mriganko da/Video_claude_code/hyperframes-ai-video-generation"
/opt/homebrew/opt/python@3.12/bin/python3.12 -m venv .venv
source .venv/bin/activate
python --version   # must print 3.12.x
```

- [ ] **Step 2: Install Kokoro + TTS deps into the venv**

```bash
pip install kokoro python-dotenv soundfile numpy
```

- [ ] **Step 3: Install espeak-ng (system-wide, needed for Kokoro phoneme conversion)**

```bash
brew install espeak
espeak-ng --version   # confirm it's on PATH
```

- [ ] **Step 4: Install the Archon binary and point it at Claude Code**

```bash
curl -fsSL https://archon.diy/install | bash
echo 'export CLAUDE_BIN_PATH="/opt/homebrew/bin/claude"' >> ~/.zshrc
source ~/.zshrc
archon --version
```

- [ ] **Step 5: Create `.archon/.env` from the example and set the Kokoro block**

```bash
cp .env.example .archon/.env
```

Edit `.archon/.env` and set (leave `KOKORO_VOICE` on its current default for now — Task 3 picks the real value):

```
KOKORO_LANG_CODE=a
```

- [ ] **Step 6: Verify the whole chain with a smoke test**

```bash
source .venv/bin/activate
python -c "import kokoro, soundfile, numpy; from dotenv import load_dotenv; load_dotenv('.archon/.env'); print('OK')"
archon doctor
```

Expected: `OK` printed, and `archon doctor` reports a reachable database line (SQLite by default) with no fatal errors.

- [ ] **Step 7: Commit the env template change (not the venv or .env itself — both are gitignored)**

```bash
git status --short
```

Expected: `.venv/` and `.archon/.env` do NOT appear (already covered by `.gitignore` per the repo's existing `.env.example` pattern — confirm this before proceeding; if either is untracked-but-not-ignored, add them to `.gitignore` before continuing). Nothing to commit from this task.

---

### Task 2: Script, pronunciation audit, and brand assets

**Files:**
- Create: `videos/samyak-financial-reconciliation/script.txt`
- Create: `templates/long-form/samyak/PRONUNCIATION.md`
- Create: `templates/long-form/samyak/assets/samyak-logo-dark.svg`
- Create: `templates/long-form/samyak/assets/samyak-favicon.svg`

**Interfaces:**
- Produces: a 9-blank-line-block `script.txt` matching the chapter table in the spec, ready for `scripts/kokoro-tts.py`. Produces the two brand SVGs other tasks reference as `assets/samyak-logo-dark.svg` and `assets/samyak-favicon.svg`.

- [ ] **Step 1: Create the output video directory**

```bash
mkdir -p "videos/samyak-financial-reconciliation"
```

- [ ] **Step 2: Write `script.txt`**

Heteronym/pronunciation audit against `.claude/rules/tts-pronunciation.md`: the script contains `ERP`, `SOX 404`, `MT940`, `CFOs` — all need spelled-out overrides per that rule's acronym-vs-word decision tree (`ERP`/`MT940`/`CFOs` are true initialisms → spell out; `SOX` is finance-jargon shorthand pronounced as a word, not initials → write phonetically). No true heteronyms (`live`, `lead`, `minute`, etc.) appear in the script. "close" (financial close) is used in its correct verb-derived noun sense throughout and is left as-is per the rule's guidance to trust engine context.

Create `videos/samyak-financial-reconciliation/script.txt` with this exact content:

```
<!-- TTS pronunciation overrides for this video:
     - ERP: "E R P" (true initialism)
     - SOX 404: "socks four oh four" (finance-jargon shorthand, spoken as a word — not letter-by-letter)
     - MT940: "M T nine forty" (true initialism + number, not spelled digit-by-digit as "nine four zero")
     - CFOs: "C F Os" (true initialism, pluralized)
     - AI: kept as "AI" — eleven_multilingual_v2 / Kokoro both read it correctly natively
-->

Every month, finance teams race against the clock. Yet despite E R P investments, reconciliation still delays the close. Not because transactions don't match. Because everything around matching is broken. Exceptions buried in email. Approvals scattered across inboxes. Adjustments made with no clear record of why. And months later, when auditors ask, teams spend hours reconstructing decisions from memory. The real problem isn't matching. It's control. Transparency. Auditability. That's exactly what Samyak was built to solve.

Samyak is an AI-powered reconciliation platform built for finance teams that want faster closes without sacrificing governance. It automatically matches transactions, surfaces only the exceptions that truly require human judgment, and records every decision in a complete, immutable audit trail. Let's see how.

Samyak connects directly to your financial ecosystem. General Ledger. Accounts Receivable. Payroll. Consolidation entries. And bank statements, parsed through a native SWIFT M T nine forty engine, not spreadsheet imports or manual formatting. No re-keying. No version confusion. And reconciliation doesn't stop with structured data. Upload a receipt, or simply snap a photo. Samyak's AI extracts the vendor, amount, currency, and date, assigning a confidence score to every field. If confidence is low, it asks for a quick human review. Nothing is silently accepted. Once confirmed, every transaction enters the same reconciliation engine. One workflow. One source of truth.

Now the intelligence begins. Level One. Deterministic matching. Exact amounts. Invoice references. Purchase Orders. Business-day tolerance. Fast. Accurate. Reliable. Level Two. AI-powered fuzzy matching. Vendor name variations. Bank charges. Lump-sum payments intelligently decomposed using scalable subset-sum optimization. Not demo logic. Enterprise-scale reconciliation. Level Three. Intercompany validation. Cross-entity verification. Automatic elimination checks. Potential mismatches are identified before financial close, not after. Together, these three AI layers automatically reconcile the vast majority of transactions. Only the true exceptions remain.

And that's where Samyak changes the game. Every exception is automatically prioritized. Not by age, but by financial impact and business risk. A suspicious wire instruction? Immediately escalated. An unusual vendor mismatch? Flagged before money leaves the organization. Each exception arrives with complete AI reasoning. What was checked. What matched. What failed. And exactly why. Analysts don't investigate from scratch. They decide. Approve. Escalate. Recover. Reject. Or request additional evidence. Need to write off an immaterial variance? Materiality rules are already enforced. Need to reverse a payment? Done. Without losing a single step of audit history.

Approvals flow automatically, based on transaction type, value, and organizational policy. Treasury. Controllers. Finance leadership. Everyone works from one platform, with complete context. Need answers instantly? Ask Samyak's AI Copilot. Why is cash reconciliation lower this month? Show unreconciled payroll entries above fifty thousand. Which approvals are blocking close? Answers come directly from your live financial data. Grounded. Traceable. Never fabricated.

This is where Samyak truly stands apart. Most reconciliation systems tell you what matched. Samyak tells you who reviewed it. What decision was made. Why it was approved. And every action taken along the way. All preserved in an immutable audit log. Fully exportable. Aligned with SOX 404 evidence standards. When auditors ask six months later, the evidence package is already waiting. Generated in seconds. Not assembled over days.

But reconciliation is only part of the story. Samyak orchestrates the entire financial close. Every activity. Every owner. Every S L A. Every dependency. Visible in real time. Blocking issues surface immediately. Leadership always knows what's delaying close. No status meetings. No spreadsheet trackers. No chasing updates. For C F Os, one live dashboard delivers everything that matters. Match rates. Exception trends. Financial exposure. Value at risk. Progress against previous close cycles. Real-time visibility. Real-time confidence.

High automation. Fewer manual investigations. Complete auditability. Faster financial close. But more importantly, confidence in every financial decision. Because reconciliation isn't just about matching numbers. It's about trusting every number that reaches your financial statements. Samyak. A name that means Right. Complete. Correct. Financial reconciliation, done right.
```

- [ ] **Step 3: Verify the chapter-block count matches the 9-chapter spec**

```bash
awk 'BEGIN{RS="";c=0} {c++} END{print c}' videos/samyak-financial-reconciliation/script.txt
```

Expected: `10` (the leading HTML-comment block counts as one blank-line-delimited record, plus the 9 chapter blocks = 10). If it prints anything else, a blank line was added or removed inside a chapter paragraph — fix before continuing.

- [ ] **Step 4: Write `templates/long-form/samyak/PRONUNCIATION.md`**

```bash
mkdir -p templates/long-form/samyak/assets
```

Create `templates/long-form/samyak/PRONUNCIATION.md`:

```markdown
# Samyak long-form — pronunciation notes

Audited against `.claude/rules/tts-pronunciation.md`. Overrides applied
directly in `videos/samyak-financial-reconciliation/script.txt` (see its
leading HTML comment block):

| Term | Category | Spoken as |
|---|---|---|
| ERP | true initialism | E R P |
| SOX 404 | finance-jargon shorthand (spoken as a word, not letters) | "socks four oh four" |
| MT940 | true initialism + number | M T nine forty |
| CFOs | true initialism, pluralized | C F Os |
| AI | native-correct on both ElevenLabs and Kokoro | AI |

No true heteronyms (`live`, `lead`, `minute`, `read`, `object`, `present`,
`record`, `convert`, `desert`) appear in this script. "close" (financial
close) is used consistently in its intended sense throughout — left as-is
per the rule's "trust context" default.
```

- [ ] **Step 5: Copy the real Samyak logo SVGs into the template's assets folder**

```bash
gh api "repos/arkabera2004/samyak/contents/frontend/src/assets/samyak-logo-dark.svg" --jq '.content' \
  | base64 -d > templates/long-form/samyak/assets/samyak-logo-dark.svg
gh api "repos/arkabera2004/samyak/contents/frontend/src/assets/samyak-favicon.svg" --jq '.content' \
  | base64 -d > templates/long-form/samyak/assets/samyak-favicon.svg
```

- [ ] **Step 6: Verify both SVGs are valid and non-empty**

```bash
for f in templates/long-form/samyak/assets/*.svg; do
  echo "$f: $(wc -c < "$f") bytes"
  head -c 60 "$f"; echo
done
```

Expected: both files >1000 bytes and start with `<svg`.

- [ ] **Step 7: Commit**

```bash
git add videos/samyak-financial-reconciliation/script.txt \
        templates/long-form/samyak/PRONUNCIATION.md \
        templates/long-form/samyak/assets/samyak-logo-dark.svg \
        templates/long-form/samyak/assets/samyak-favicon.svg
git commit -m "$(cat <<'EOF'
Add Samyak long-form script, pronunciation audit, and brand assets

Co-Authored-By: Claude Sonnet 5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01QZWeedXiKG62F9k6EwEaLs
EOF
)"
```

---

### Task 3: Voice sampling and selection

**Files:**
- Create: `videos/samyak-financial-reconciliation/voice-samples/` (temporary, gitignored — sample-only, deleted after selection in Step 6)

**Interfaces:**
- Consumes: `videos/samyak-financial-reconciliation/script.txt` (Task 2) — only the Hook chapter's first sentence is sampled.
- Produces: `KOKORO_VOICE=<chosen>` written into `.archon/.env` (Task 1's file).

- [ ] **Step 1: Extract the hook sentence into a temporary sample script**

```bash
source .venv/bin/activate
mkdir -p videos/samyak-financial-reconciliation/voice-samples
cat > /tmp/samyak-hook-sample.txt <<'EOF'
Every month, finance teams race against the clock. Yet despite E R P investments, reconciliation still delays the close.
EOF
```

- [ ] **Step 2: Generate the same line in 3 candidate voices**

```bash
for v in am_michael am_onyx af_heart; do
  mkdir -p "videos/samyak-financial-reconciliation/voice-samples/$v"
  cp /tmp/samyak-hook-sample.txt "videos/samyak-financial-reconciliation/voice-samples/$v/script.txt"
  python scripts/kokoro-tts.py "videos/samyak-financial-reconciliation/voice-samples/$v" --voice "$v"
done
```

- [ ] **Step 3: Verify each sample produced audio**

```bash
for v in am_michael am_onyx af_heart; do
  ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1 \
    "videos/samyak-financial-reconciliation/voice-samples/$v/audio/narration.wav"
done
```

Expected: three non-zero durations printed (roughly 4-7s each).

- [ ] **Step 4: Present the 3 samples to the user for listening and selection**

Use `SendUserFile` to send the three `narration.wav` files (rename in-place to `am_michael.wav`, `am_onyx.wav`, `af_heart.wav` for clarity before sending) with a short caption asking which voice fits the fintech-explainer tone. Wait for the user's choice before continuing.

- [ ] **Step 5: Write the chosen voice into `.archon/.env`**

```bash
# Replace <CHOSEN_VOICE> with the user's pick, e.g. am_michael
sed -i '' 's/^KOKORO_VOICE=.*/KOKORO_VOICE=<CHOSEN_VOICE>/' .archon/.env
grep KOKORO_VOICE .archon/.env
```

Expected: prints `KOKORO_VOICE=<CHOSEN_VOICE>`. If the line doesn't exist yet, append it instead: `echo 'KOKORO_VOICE=<CHOSEN_VOICE>' >> .archon/.env`.

- [ ] **Step 6: Clean up the sample directory (not part of the final video output)**

```bash
rm -rf videos/samyak-financial-reconciliation/voice-samples /tmp/samyak-hook-sample.txt
```

No commit for this task — `.archon/.env` is gitignored and the samples are deleted.

---

### Task 4: `compute_timings_longform.py`

**Files:**
- Create: `scripts/compute_timings_longform.py`
- Create: `scripts/test_compute_timings_longform.py`

**Interfaces:**
- Consumes: a `transcript.json` shaped as `{"words": [{"word": str, "start": float, "end": float}, ...]}` (same shape `kokoro-tts.py` and `elevenlabs-tts.py` both produce).
- Produces: `find_chapter_boundaries(transcript: dict, chapter_openers: list[list[str]]) -> list[float]` — a list of N start times in seconds, one per chapter, found by locating each chapter's first few words in the transcript's word stream in order.

- [ ] **Step 1: Write the failing test**

Create `scripts/test_compute_timings_longform.py`:

```python
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from compute_timings_longform import find_chapter_boundaries


def _word(text, start, end):
    return {"word": text, "start": start, "end": end}


def test_find_chapter_boundaries_basic():
    transcript = {
        "words": [
            _word("Every", 0.40, 0.60),
            _word("month,", 0.60, 0.90),
            _word("finance", 0.95, 1.30),
            _word("teams", 1.30, 1.60),
            _word("race", 1.65, 1.90),
            _word("Samyak", 34.10, 34.60),
            _word("is", 34.65, 34.80),
            _word("an", 34.80, 34.95),
            _word("AI-powered", 35.00, 35.70),
        ],
    }
    openers = [
        ["Every", "month,", "finance"],
        ["Samyak", "is", "an"],
    ]
    boundaries = find_chapter_boundaries(transcript, openers)
    assert boundaries == [0.40, 34.10]


def test_find_chapter_boundaries_raises_on_missing_opener():
    transcript = {"words": [_word("Hello", 0.0, 0.5)]}
    openers = [["Hello"], ["Missing", "Phrase"]]
    try:
        find_chapter_boundaries(transcript, openers)
        assert False, "expected ValueError"
    except ValueError as e:
        assert "Missing Phrase" in str(e) or "chapter 2" in str(e)


if __name__ == "__main__":
    test_find_chapter_boundaries_basic()
    test_find_chapter_boundaries_raises_on_missing_opener()
    print("OK")
```

- [ ] **Step 2: Run the test file to confirm it fails (module doesn't exist yet)**

```bash
source .venv/bin/activate
python scripts/test_compute_timings_longform.py
```

Expected: `ModuleNotFoundError: No module named 'compute_timings_longform'`.

- [ ] **Step 3: Implement `scripts/compute_timings_longform.py`**

```python
"""Derive real chapter boundaries for the Samyak long-form video from a
Kokoro/ElevenLabs transcript.json — mirrors compute_timings.py's role for
the shorts pipeline, but for an N-chapter long-form video instead of a
fixed 4-phase rhythm.

Usage:
  python scripts/compute_timings_longform.py <project_dir> <chapters.json>

<chapters.json> is a JSON array of chapter-opener word lists, e.g.:
  [["Every", "month,", "finance"], ["Samyak", "is", "an"], ...]

Prints a JSON array of chapter start times (seconds), one per chapter, to
stdout. Also writes the same array to <project_dir>/chapter-timings.json.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path


def _normalize(word: str) -> str:
    return word.strip().strip(".,!?\"'").lower()


def find_chapter_boundaries(transcript: dict, chapter_openers: list[list[str]]) -> list[float]:
    """Find the start time of each chapter by matching its opener word
    sequence against the transcript's word stream, in order.

    Search resumes from the end of the previously found match, so repeated
    words across chapters (e.g. "Samyak" appearing multiple times) don't
    accidentally match an earlier occurrence.
    """
    words = transcript["words"]
    norm_words = [_normalize(w["word"]) for w in words]
    boundaries: list[float] = []
    search_from = 0

    for chapter_index, opener in enumerate(chapter_openers):
        norm_opener = [_normalize(w) for w in opener]
        found_at = None
        for i in range(search_from, len(norm_words) - len(norm_opener) + 1):
            if norm_words[i:i + len(norm_opener)] == norm_opener:
                found_at = i
                break
        if found_at is None:
            raise ValueError(
                f"chapter {chapter_index + 1} opener {' '.join(opener)!r} "
                f"not found in transcript after word index {search_from}"
            )
        boundaries.append(words[found_at]["start"])
        search_from = found_at + len(norm_opener)

    return boundaries


def main() -> int:
    if len(sys.argv) != 3:
        print(__doc__)
        return 1

    project_dir = Path(sys.argv[1])
    chapters_path = Path(sys.argv[2])

    transcript = json.loads((project_dir / "transcript.json").read_text())
    chapter_openers = json.loads(chapters_path.read_text())

    boundaries = find_chapter_boundaries(transcript, chapter_openers)

    out_path = project_dir / "chapter-timings.json"
    out_path.write_text(json.dumps(boundaries, indent=2))
    print(json.dumps(boundaries))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

- [ ] **Step 4: Run the test to verify it passes**

```bash
python scripts/test_compute_timings_longform.py
```

Expected: `OK` printed, no assertion errors.

- [ ] **Step 5: Commit**

```bash
git add scripts/compute_timings_longform.py scripts/test_compute_timings_longform.py
git commit -m "$(cat <<'EOF'
Add compute_timings_longform.py for chapter-boundary detection

Co-Authored-By: Claude Sonnet 5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01QZWeedXiKG62F9k6EwEaLs
EOF
)"
```

---

### Task 5: Generate full narration and chapter timings

**Files:**
- Create: `videos/samyak-financial-reconciliation/audio/narration.wav`
- Create: `videos/samyak-financial-reconciliation/transcript.json`
- Create: `videos/samyak-financial-reconciliation/chapter-openers.json`
- Create: `videos/samyak-financial-reconciliation/chapter-timings.json`

**Interfaces:**
- Consumes: `script.txt` (Task 2), `KOKORO_VOICE` in `.archon/.env` (Task 3), `find_chapter_boundaries` from `scripts/compute_timings_longform.py` (Task 4).
- Produces: `chapter-timings.json` — a 9-element array of chapter start times in seconds — consumed by Task 7 onward when writing GSAP timeline anchors in `index.html`.

- [ ] **Step 1: Generate the full narration**

```bash
source .venv/bin/activate
python scripts/kokoro-tts.py videos/samyak-financial-reconciliation
```

- [ ] **Step 2: Verify output files and total duration**

```bash
ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1 \
  videos/samyak-financial-reconciliation/audio/narration.wav
python -c "import json; t=json.load(open('videos/samyak-financial-reconciliation/transcript.json')); print(len(t['words']), 'words')"
```

Expected: duration roughly 280-320 seconds (script is ~800 words at natural pace + 8 inter-chapter 0.4s breaks); word count roughly 750-850.

- [ ] **Step 3: Write `chapter-openers.json` — the first 3 words of each of the 9 chapters, exactly as they appear post-pronunciation-override in `script.txt`**

```bash
cat > videos/samyak-financial-reconciliation/chapter-openers.json <<'EOF'
[
  ["Every", "month,", "finance"],
  ["Samyak", "is", "an"],
  ["Samyak", "connects", "directly"],
  ["Now", "the", "intelligence"],
  ["And", "that's", "where"],
  ["Approvals", "flow", "automatically,"],
  ["This", "is", "where"],
  ["But", "reconciliation", "is"],
  ["High", "automation."]
]
EOF
```

- [ ] **Step 4: Run `compute_timings_longform.py` against the real transcript**

```bash
python scripts/compute_timings_longform.py \
  videos/samyak-financial-reconciliation \
  videos/samyak-financial-reconciliation/chapter-openers.json
```

- [ ] **Step 5: Verify the 9 boundaries are monotonically increasing and roughly match the script's own act timestamps**

```bash
python -c "
import json
b = json.load(open('videos/samyak-financial-reconciliation/chapter-timings.json'))
assert len(b) == 9, f'expected 9 boundaries, got {len(b)}'
assert all(b[i] < b[i+1] for i in range(len(b)-1)), f'not monotonic: {b}'
print('boundaries:', [round(x, 1) for x in b])
"
```

Expected: 9 increasing floats printed, roughly near (but not required to exactly equal, since real speech pacing differs from the script's illustrative timestamps) `0, 35, 55, 95, 140, 178, 210, 235, 270` — sanity-check by eye; if any boundary is wildly off (e.g. off by >30s from its neighbor's expected gap), the opener match likely landed on a wrong occurrence — inspect `transcript.json` manually around that index and adjust `chapter-openers.json`.

- [ ] **Step 6: Commit the generated audio/transcript artifacts**

```bash
git add videos/samyak-financial-reconciliation/audio/narration.wav \
        videos/samyak-financial-reconciliation/transcript.json \
        videos/samyak-financial-reconciliation/chapter-openers.json \
        videos/samyak-financial-reconciliation/chapter-timings.json
git commit -m "$(cat <<'EOF'
Generate Samyak narration and derive chapter timings

Co-Authored-By: Claude Sonnet 5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01QZWeedXiKG62F9k6EwEaLs
EOF
)"
```

---

### Task 6: Template skeleton — `templates/long-form/samyak/`

**Files:**
- Create: `templates/long-form/samyak/meta.json`
- Create: `templates/long-form/samyak/hyperframes.json`
- Create: `templates/long-form/samyak/DESIGN.md`
- Create: `templates/long-form/samyak/README.md`
- Create: `templates/long-form/samyak/index.html`

**Interfaces:**
- Consumes: `templates/shorts/anthropic/meta.json` and `hyperframes.json` as structural references (read, don't copy verbatim — dimensions and duration differ).
- Produces: a 1920×1080 composition shell with 9 empty `<div class="clip phase" id="phase1">` … `id="phase9">` mounts, global CSS custom properties for the palette/fonts, and an `<audio>` element wired to `audio/narration.wav`. Later tasks (7-10) fill in each phase's content; this task only needs to lint clean as an empty shell.

- [ ] **Step 1: Read the reference template's meta/hyperframes shape**

```bash
cat templates/shorts/anthropic/meta.json
cat templates/shorts/anthropic/hyperframes.json
```

- [ ] **Step 2: Create `templates/long-form/samyak/meta.json`**

```json
{
  "id": "samyak",
  "name": "Samyak — Financial Reconciliation, Done Right"
}
```

(Match whatever additional keys `templates/shorts/anthropic/meta.json` has — copy its exact key set, substituting values for Samyak.)

- [ ] **Step 3: Create `templates/long-form/samyak/hyperframes.json`**

Copy `templates/shorts/anthropic/hyperframes.json` verbatim, then change `width` to `1920`, `height` to `1080`, and `duration` to match the real narration length from Task 5 Step 2 (round up to the nearest whole second, plus 1s of trailing hold).

- [ ] **Step 4: Create the `index.html` shell**

```html
<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<title>Samyak — Financial Reconciliation, Done Right</title>
<style>
  :root {
    --bg: #05070A;
    --panel: #0D1117;
    --panel-light: #131A24;
    --border: #1F2937;
    --text-1: #F1F5F9;
    --text-2: #94A3B8;
    --text-muted: #64748B;
    --accent: #F0731A;
    --accent-light: #FA8D23;
    --accent-dark: #DC440C;
    --danger: #f43f5e;
    --warn: #f59e0b;
    --ok: #22c55e;
    --info-blue: #38bdf8;
    --purple: #a855f7;
    --sans: 'Inter', system-ui, sans-serif;
    --mono: 'JetBrains Mono', ui-monospace, monospace;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body {
    width: 1920px; height: 1080px;
    background: var(--bg);
    color: var(--text-1);
    font-family: var(--sans);
    overflow: hidden;
  }
  .clip { position: absolute; top: 0; left: 0; width: 1920px; height: 1080px; }
  .phase { visibility: hidden; }
</style>
</head>
<body>

  <div id="phase1" class="clip phase" data-start="0" data-duration="1" data-track-index="1"></div>
  <div id="phase2" class="clip phase" data-start="0" data-duration="1" data-track-index="1"></div>
  <div id="phase3" class="clip phase" data-start="0" data-duration="1" data-track-index="1"></div>
  <div id="phase4" class="clip phase" data-start="0" data-duration="1" data-track-index="1"></div>
  <div id="phase5" class="clip phase" data-start="0" data-duration="1" data-track-index="1"></div>
  <div id="phase6" class="clip phase" data-start="0" data-duration="1" data-track-index="1"></div>
  <div id="phase7" class="clip phase" data-start="0" data-duration="1" data-track-index="1"></div>
  <div id="phase8" class="clip phase" data-start="0" data-duration="1" data-track-index="1"></div>
  <div id="phase9" class="clip phase" data-start="0" data-duration="1" data-track-index="1"></div>

  <audio id="narration" class="clip" data-start="0" data-duration="1"
         src="audio/narration.wav" data-track-index="0"></audio>

  <script>
    // Chapter boundaries populated from chapter-timings.json by Task 7.
    // GSAP timeline + per-phase visibility/entrance logic added in Tasks 7-10.
  </script>
</body>
</html>
```

Note: the placeholder `data-duration="1"` values on every phase div and the audio element are intentionally wrong — Task 7 replaces them with real values computed from `chapter-timings.json` and the audio's real duration once the GSAP timeline is wired in. This step only needs a shell that lints clean.

- [ ] **Step 5: Create `templates/long-form/samyak/DESIGN.md`**

```markdown
# Samyak long-form — design notes

1920×1080, 9-chapter long-form video (not the shorts 4-phase rhythm).
Palette and fonts pulled directly from the real Samyak product repo
(`arkabera2004/samyak`, `frontend/tailwind.config.js` +
`frontend/src/index.css`) — see the Global Constraints section of
`docs/superpowers/plans/2026-07-31-samyak-longform.md` for exact values.

Chapter map (see the same plan doc's Task 7-10 for per-chapter content):

1. Hook — cold open, problem statement
2. Introduction — platform positioning
3. Data Ingestion — source icons, MT940, receipt AI-extraction
4. AI Matching Engine — L1/L2/L3 tiers
5. Exception Intelligence — priority queue + AI reasoning
6. AI Copilot & Workflow — approval routing + copilot chat
7. Audit & Governance — immutable audit log, SOX evidence package
8. Financial Close — live close dashboard
9. Closing — wordmark + tagline hold

Bookend clips (`generic_vids/`) are NOT part of this composition — they're
concatenated onto the rendered output via ffmpeg in Task 11.
```

- [ ] **Step 6: Create `templates/long-form/samyak/README.md`**

```markdown
# Samyak long-form template

Purpose-built 1920×1080 template for the Samyak product video. Not a
brand-swappable reusable template like `templates/shorts/*` — this one is
scoped to this single video. See `DESIGN.md` for the chapter map and
`PRONUNCIATION.md` for the TTS pronunciation audit.
```

- [ ] **Step 7: Lint the empty shell**

```bash
npx hyperframes lint templates/long-form/samyak
```

Expected: 0 errors (warnings about unused phases are acceptable at this stage — later tasks fill them in).

- [ ] **Step 8: Commit**

```bash
git add templates/long-form/samyak/
git commit -m "$(cat <<'EOF'
Scaffold templates/long-form/samyak/ composition shell

Co-Authored-By: Claude Sonnet 5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01QZWeedXiKG62F9k6EwEaLs
EOF
)"
```

---

### Task 7: Wire the GSAP timeline and build Chapters 1-2 (Hook, Introduction)

**Files:**
- Modify: `templates/long-form/samyak/index.html`

**Interfaces:**
- Consumes: `chapter-timings.json` (Task 5) for the 9 real `data-start` values; `assets/samyak-logo-dark.svg` (Task 2) for the logo lock-up in Chapter 2.
- Produces: `#phase1` (Hook) and `#phase2` (Introduction) fully built, GSAP master timeline established (all 9 `data-start`/`data-duration` values set from `chapter-timings.json` + the real audio duration), remaining phases 3-9 still empty divs (filled in Tasks 8-10) but correctly timed/positioned in the timeline so lint stays clean.

- [ ] **Step 1: Read the real chapter timings and total duration**

```bash
cat videos/samyak-financial-reconciliation/chapter-timings.json
ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1 \
  videos/samyak-financial-reconciliation/audio/narration.wav
```

- [ ] **Step 2: Update every phase div's `data-start`/`data-duration` and the audio element's `data-duration` in `index.html`**

Using the 9 values from `chapter-timings.json` (call them `T1..T9`) and the total audio duration `TOTAL`:
- `#phase1`: `data-start="0"` `data-duration="T2 - 0"`
- `#phase2`: `data-start="T2"` `data-duration="T3 - T2"`
- `#phase3`: `data-start="T3"` `data-duration="T4 - T3"`
- ... (same pattern through `#phase8`)
- `#phase9`: `data-start="T9"` `data-duration="(TOTAL + 1.5) - T9"` (+1.5s trailing hold before the composition ends, matching `DESIGN.md`'s "held clean" requirement for the Closing chapter)
- `#narration audio`: `data-duration="TOTAL + 1.5"`

Also update `hyperframes.json`'s `duration` field (Task 6) to `TOTAL + 1.5` if it wasn't already set precisely.

- [ ] **Step 3: Build Chapter 1 — Hook (`#phase1`)**

Apply `visual-pacing-5s.md` (no gap >5s) and standard typography for 1920×1080 (headline sizing follows the existing shorts hero-slam proportions scaled for a wider canvas — roughly 90-140px for the dominant line, 32-40px for supporting text; there's no long-form-specific size table, so use judgment consistent with readability at 16:9 desk-viewing distance per `shorts-typography.md`'s own note that long-form tolerates smaller text than vertical).

Content beats, timed relative to `T1=0`:
- 0.0-0.5s: cut to black panel, overline fades in: `"THE CLOSE PROBLEM"` (mono, `--text-muted`, small caps)
- narration reaches "Not because transactions don't match" (~word-timestamp lookup in `transcript.json`): a struck-through ghost checklist of "Exceptions · Approvals · Adjustments" items step-reveals one at a time per `step-by-step-reveal.md` (3 items, ≥3s apart)
- narration reaches "control. transparency. auditability" (the triad): three words slam in sequence, each staying on screen, building to the full triad held together
- narration reaches "Samyak was built to solve": Samyak favicon mark fades in beside the triad, phase holds until `T2`

Use `tl.set()` + `tl.to()` for all reveals (never `tl.from()`) per `step-by-step-reveal.md`'s hidden-until-reveal pattern. Look up each narration cue's real `start` time in `transcript.json` by grepping for the anchor word (e.g. `python -c "import json; t=json.load(open('videos/samyak-financial-reconciliation/transcript.json')); print([w for w in t['words'] if w['word'].lower().startswith('control')])"`).

- [ ] **Step 4: Build Chapter 2 — Introduction (`#phase2`)**

- 0.0-0.6s: Samyak logo lock-up (`assets/samyak-logo-dark.svg`) scales/fades in, centered
- narration reaches "AI-powered reconciliation platform": one-line positioning statement types/fades in below the logo: `"AI-powered reconciliation, built for governed, faster closes."`
- narration reaches "Let's see how": logo lock-up shrinks to a corner position (top-left, matching the brand-chrome convention used throughout the remaining chapters), positioning statement fades out — this transition motion is what satisfies the 5s pacing rule for the tail of this short phase

- [ ] **Step 5: Lint**

```bash
npx hyperframes lint templates/long-form/samyak
```

Expected: 0 errors. Fix any reported issues before continuing.

- [ ] **Step 6: Self-check against the pacing rules**

For `#phase1` and `#phase2`, list every entrance's timestamp and confirm no consecutive gap exceeds 5.0s (per `visual-pacing-5s.md`'s audit procedure) and every enumerated list (the 3-item ghost checklist) reveals one item at a time with ≥3s spacing (per `step-by-step-reveal.md`).

- [ ] **Step 7: Commit**

```bash
git add templates/long-form/samyak/index.html templates/long-form/samyak/hyperframes.json
git commit -m "$(cat <<'EOF'
Wire GSAP timeline and build Samyak Hook + Introduction chapters

Co-Authored-By: Claude Sonnet 5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01QZWeedXiKG62F9k6EwEaLs
EOF
)"
```

---

### Task 8: Build Chapters 3-4 (Data Ingestion, AI Matching Engine)

**Files:**
- Modify: `templates/long-form/samyak/index.html`

**Interfaces:**
- Consumes: `#phase3`/`#phase4` timing set in Task 7; `videos/samyak-financial-reconciliation/transcript.json` for word-anchor lookups.
- Produces: `#phase3` and `#phase4` fully built.

- [ ] **Step 1: Build Chapter 3 — Data Ingestion (`#phase3`)**

- Phase opens with an overline `"DATA INGESTION"` + headline `"Connects directly to your financial ecosystem."`
- 4-item source row (General Ledger / Accounts Receivable / Payroll / Consolidation) step-reveals one per narration mention, each as an icon+label pill (per `step-by-step-reveal.md`, ≥3s apart, matched to each source's word-timestamp in `transcript.json`)
- narration reaches "SWIFT M T nine forty engine": a bank-statement card mockup slides in showing parsed fields (date/amount/reference), with a small "MT940" mono badge — NOT a bar-chart overlay (no chart present here, so `screenshot-anchor-markers.md` doesn't apply)
- narration reaches "snap a photo": a receipt-photo card mockup appears with 4 extracted fields (vendor/amount/currency/date), each field getting a small confidence-percentage pill beside it, revealed one at a time
- narration reaches "one source of truth": all ingestion sources visually converge (simple GSAP position/opacity convergence toward a single funnel point) as the phase's closing beat before `T4`

- [ ] **Step 2: Build Chapter 4 — AI Matching Engine (`#phase4`)**

- Phase opens with overline `"AI MATCHING ENGINE"` + headline `"Now the intelligence begins."`
- 3-tier vertical stack, one tier revealed per narration's "Level One" / "Level Two" / "Level Three" cue (word-anchor lookup), each tier a card with:
  - Level One: "Deterministic" badge (`--ok` accent) + sub-points (Exact amounts / Invoice references / POs / Business-day tolerance) step-revealed within that card
  - Level Two: "Fuzzy / Netting" badge (`--info-blue` accent) + sub-points (Vendor variations / Bank charges / Lump-sum subset-sum)
  - Level Three: "Intercompany" badge (`--purple` accent) + sub-points (Cross-entity verification / Elimination checks)
- Closing beat: all 3 tier cards visible together, a summary line fades in below: `"Only the true exceptions remain."` — held until `T5`

- [ ] **Step 3: Lint**

```bash
npx hyperframes lint templates/long-form/samyak
```

Expected: 0 errors.

- [ ] **Step 4: Self-check against pacing + reveal rules for both phases (same procedure as Task 7 Step 6)**

- [ ] **Step 5: Commit**

```bash
git add templates/long-form/samyak/index.html
git commit -m "$(cat <<'EOF'
Build Samyak Data Ingestion and AI Matching Engine chapters

Co-Authored-By: Claude Sonnet 5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01QZWeedXiKG62F9k6EwEaLs
EOF
)"
```

---

### Task 9: Build Chapters 5-6 (Exception Intelligence, AI Copilot & Workflow)

**Files:**
- Modify: `templates/long-form/samyak/index.html`

**Interfaces:**
- Consumes: `#phase5`/`#phase6` timing set in Task 7; `transcript.json` word anchors.
- Produces: `#phase5` and `#phase6` fully built.

- [ ] **Step 1: Build Chapter 5 — Exception Intelligence (`#phase5`)**

- Overline `"EXCEPTION INTELLIGENCE"` + headline `"Every exception is automatically prioritized."`
- 2-card priority queue mockup: a `--danger`-badged "Suspicious wire instruction — Escalated" card and a `--warn`-badged "Unusual vendor mismatch — Flagged" card, revealed one at a time on their respective narration cues
- narration reaches "complete AI reasoning": one card expands (scale + height animation) to reveal a 4-line reasoning readout (`Checked: ...` / `Matched: ...` / `Failed: ...` / `Why: ...`), each line step-revealed
- narration lists the analyst actions ("Approve. Escalate. Recover. Reject."): a horizontal row of 4 action-pill chips step-reveals in sync (quick-stagger acceptable here since narration names them in rapid one-word succession, matching the `step-by-step-reveal.md` exception for fast-named lists)
- Closing beat: pills settle, held until `T6`

- [ ] **Step 2: Build Chapter 6 — AI Copilot & Workflow (`#phase6`)**

- Overline `"AI COPILOT & WORKFLOW"` + headline `"Approvals flow automatically."`
- 3-role approval routing row (Treasury / Controllers / Finance leadership) step-reveals per narration mention
- narration reaches "Ask Samyak's AI Copilot": a chat-panel mockup (dark `--panel` card, `--accent` user-message bubble) appears with one of the script's 3 sample questions typed in: `"Why is cash reconciliation lower this month?"`, followed by a copilot response bubble fading in below it
- narration reaches "Grounded. Traceable. Never fabricated.": 3 small check-mark pills step-reveal beside the copilot response, one per word, held until `T7`

- [ ] **Step 3: Lint**

```bash
npx hyperframes lint templates/long-form/samyak
```

Expected: 0 errors.

- [ ] **Step 4: Self-check against pacing + reveal rules for both phases**

- [ ] **Step 5: Commit**

```bash
git add templates/long-form/samyak/index.html
git commit -m "$(cat <<'EOF'
Build Samyak Exception Intelligence and Copilot/Workflow chapters

Co-Authored-By: Claude Sonnet 5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01QZWeedXiKG62F9k6EwEaLs
EOF
)"
```

---

### Task 10: Build Chapters 7-9 (Audit & Governance, Financial Close, Closing)

**Files:**
- Modify: `templates/long-form/samyak/index.html`

**Interfaces:**
- Consumes: `#phase7`/`#phase8`/`#phase9` timing set in Task 7; `transcript.json` word anchors; `assets/samyak-logo-dark.svg`.
- Produces: `#phase7`, `#phase8`, `#phase9` fully built. Composition is now content-complete end to end.

- [ ] **Step 1: Build Chapter 7 — Audit & Governance (`#phase7`)**

- Overline `"AUDIT & GOVERNANCE"` + headline `"Most systems tell you what matched. Samyak tells you why."`
- Vertical audit-log timeline: 3 log entries step-reveal one at a time (`Who reviewed it` / `What decision was made` / `Why it was approved`), each a small mono-font timeline row with a connecting line drawn in (SVG stroke-dashoffset animation — new geometry each time, satisfies the pacing rule)
- narration reaches "SOX 404 evidence standards": a "SOX 404" mono badge (`--accent`) appears
- narration reaches "Generated in seconds": a receipt-style card slides up: `"Evidence package — generated in seconds"` with a small clock/checkmark icon, held until `T8`

- [ ] **Step 2: Build Chapter 8 — Financial Close (`#phase8`)**

- Overline `"FINANCIAL CLOSE"` + headline `"Samyak orchestrates the entire financial close."`
- 4-tile dashboard mockup (Match rate / Exception trend / Value at risk / Progress vs. prior cycle), each tile step-revealing on its narration mention, using `--ok`/`--warn`/`--danger`/`--info-blue` accents respectively for visual variety consistent with the real product's semantic color usage
- narration reaches "Real-time visibility. Real-time confidence.": all 4 tiles pulse very briefly in sequence (subtle scale-pulse — acceptable as a closing flourish since the tiles themselves are already-revealed content, not new information; the sequence itself acts as the required sub-5s beat) then hold until `T9`

- [ ] **Step 3: Build Chapter 9 — Closing (`#phase9`)**

- Samyak full logo lock-up (`assets/samyak-logo-dark.svg`) center-scales in
- narration reaches "Right. Complete. Correct.": the three words slam in one at a time below the logo (step-by-step per `step-by-step-reveal.md`, this is the kind of short 2-3 item list where quick stagger is acceptable — but since each word gets its own narration beat with a pause, space them to each word's real timestamp instead of a flat quick-stagger)
- narration reaches "Financial reconciliation, done right.": tagline fades in below, full composition holds static for the final ~1.5-2s before the composition ends (this is explicitly allowed as the "breath" exception in `visual-pacing-5s.md`'s "When to relax" section, capped at the same ≤2.5s this repo's shorts thumbnail-hold uses even though the thumbnail-hold rule itself doesn't apply to long-form)

- [ ] **Step 4: Full-composition lint**

```bash
npx hyperframes lint templates/long-form/samyak
npx hyperframes inspect templates/long-form/samyak
```

Expected: 0 errors from lint; 0 layout-overflow issues from inspect.

- [ ] **Step 5: Self-check against pacing + reveal rules for all 3 phases**

- [ ] **Step 6: Commit**

```bash
git add templates/long-form/samyak/index.html
git commit -m "$(cat <<'EOF'
Build Samyak Audit, Financial Close, and Closing chapters

Co-Authored-By: Claude Sonnet 5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01QZWeedXiKG62F9k6EwEaLs
EOF
)"
```

---

### Task 11: Spawn the video project, preview, and assemble the final deliverable

**Files:**
- Create: `videos/samyak-financial-reconciliation/` (composition files copied from the template — `index.html`, `meta.json`, `hyperframes.json`, `assets/`)
- Modify: `videos/samyak-financial-reconciliation/index.html` (audio `src` path, if it differs from the template's relative path)

**Interfaces:**
- Consumes: the completed `templates/long-form/samyak/` (Tasks 6-10), `audio/narration.wav` + `transcript.json` already in `videos/samyak-financial-reconciliation/` (Task 5).
- Produces: `videos/samyak-financial-reconciliation/out/samyak-financial-reconciliation.mp4` (manual render) and the final bookended deliverable `videos/samyak-financial-reconciliation/out/samyak-financial-reconciliation-final.mp4`.

- [ ] **Step 1: Copy the template into the video project directory**

```bash
cp templates/long-form/samyak/index.html videos/samyak-financial-reconciliation/index.html
cp templates/long-form/samyak/meta.json videos/samyak-financial-reconciliation/meta.json
cp templates/long-form/samyak/hyperframes.json videos/samyak-financial-reconciliation/hyperframes.json
cp -r templates/long-form/samyak/assets videos/samyak-financial-reconciliation/assets
```

- [ ] **Step 2: Lint the spawned project**

```bash
npx hyperframes lint videos/samyak-financial-reconciliation
npx hyperframes inspect videos/samyak-financial-reconciliation
```

Expected: 0 errors from both. If the audio `src="audio/narration.wav"` path breaks (it shouldn't — same relative layout), fix the path and re-lint.

- [ ] **Step 3: Launch preview and manually confirm the full runtime plays correctly**

```bash
npx hyperframes preview videos/samyak-financial-reconciliation
```

Open the printed studio URL. Confirm: total duration shown matches the real narration length (not `0:00/0:00` — see `.claude/rules/sub-composition-wiring.md` if it does), all 9 chapters play back-to-back with audio in sync, no phase is empty.

- [ ] **Step 4: Manually render the MP4 (user-triggered — never automatic per this repo's convention)**

```bash
npx hyperframes render videos/samyak-financial-reconciliation \
  -o videos/samyak-financial-reconciliation/out/samyak-financial-reconciliation.mp4
```

- [ ] **Step 5: Confirm the rendered file's frame rate matches the bookend clips before concatenating**

```bash
ffprobe -v error -select_streams v:0 -show_entries stream=r_frame_rate,width,height \
  -of default=noprint_wrappers=1 videos/samyak-financial-reconciliation/out/samyak-financial-reconciliation.mp4
```

Expected: `1920x1080` and `24/1` (matching both bookend clips, per the spec's assembly section). If the frame rate differs, insert an `fps=24` filter on the middle input in Step 6's filter graph instead of a bare concat.

- [ ] **Step 6: Assemble the final deliverable via ffmpeg concat**

```bash
ffmpeg -y \
  -i "generic_vids/RemovedWayam_AI_graphic_rotating_1080p_202607250050 (1)_gwr_video_mvp.mp4" \
  -i "videos/samyak-financial-reconciliation/out/samyak-financial-reconciliation.mp4" \
  -i "generic_vids/Animation_of_'THANK_YOU'_graphic_202607251948 (1)_gwr_video_mvp.mp4" \
  -filter_complex "[0:v][0:a][1:v][1:a][2:v][2:a]concat=n=3:v=1:a=1[v][a]" \
  -map "[v]" -map "[a]" -c:v libx264 -preset slow -crf 18 -c:a aac -b:a 192k \
  -movflags +faststart \
  "videos/samyak-financial-reconciliation/out/samyak-financial-reconciliation-final.mp4"
```

- [ ] **Step 7: Verify the final file's total duration**

```bash
ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1 \
  "videos/samyak-financial-reconciliation/out/samyak-financial-reconciliation-final.mp4"
```

Expected: roughly `4.0 + <middle duration> + 4.0` seconds, matching the sum of the intro clip, the rendered middle, and the outro clip.

- [ ] **Step 8: Commit the video project source (not the rendered MP4s — `out/` is gitignored per repo convention)**

```bash
git add videos/samyak-financial-reconciliation/index.html \
        videos/samyak-financial-reconciliation/meta.json \
        videos/samyak-financial-reconciliation/hyperframes.json \
        videos/samyak-financial-reconciliation/assets
git commit -m "$(cat <<'EOF'
Spawn Samyak long-form video project from the template

Co-Authored-By: Claude Sonnet 5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01QZWeedXiKG62F9k6EwEaLs
EOF
)"
```

- [ ] **Step 9: Send the final deliverable to the user**

Use `SendUserFile` with `videos/samyak-financial-reconciliation/out/samyak-financial-reconciliation-final.mp4`, `status: "proactive"`, and a caption noting it's the bookended final cut.

---

### Task 12: Archon workflow, command, and playbook (reproducibility)

**Files:**
- Create: `.archon/workflows/create-samyak-longform.yaml`
- Create: `.archon/commands/create-samyak-longform.md`
- Create: `.claude/skills/diy-yt-creator/new-samyak-longform.md`
- Modify: `.claude/skills/diy-yt-creator/SKILL.md`
- Modify: `README.md` (repo layout table)

**Interfaces:**
- Consumes: `.archon/workflows/create-anthropic-short.yaml` and `.archon/commands/create-anthropic-short.md` as structural references.
- Produces: a validated, reproducible workflow entry point documenting the process Tasks 2-11 just executed by hand, for any future re-run or similar long-form video.

- [ ] **Step 1: Read the reference workflow and command files**

```bash
cat .archon/workflows/create-anthropic-short.yaml
cat .archon/commands/create-anthropic-short.md
```

- [ ] **Step 2: Create `.archon/workflows/create-samyak-longform.yaml`**

Mirror the 3-node shape (`parse-input` → `precheck` → `create-short`) from `create-anthropic-short.yaml`, with these changes: `parse-input`'s bash wrapper derives only `{slug: "samyak-financial-reconciliation", title: "Samyak — Financial Reconciliation, Done Right"}` (no topic/duration/slug-guessing logic — those are fixed for this one-off video, not derived from `$ARGUMENTS`); `precheck` verifies `templates/long-form/samyak/` exists (instead of `templates/shorts/anthropic/`) and that `videos/samyak-financial-reconciliation/` doesn't already exist before a fresh run; `create-short` delegates to `.claude/commands/create-samyak-longform.md`. Keep the same `worktree.enabled: false` setting and the same Windows-bash-wrapper pattern for `parse-input` documented in this repo's `CLAUDE.md` Gotchas.

- [ ] **Step 3: Create `.archon/commands/create-samyak-longform.md`**

Mirror `.archon/commands/create-anthropic-short.md`'s structure, changing the delegated skill path to `.claude/skills/diy-yt-creator/new-samyak-longform.md`.

- [ ] **Step 4: Create `.claude/skills/diy-yt-creator/new-samyak-longform.md`**

Document the actual sequence Tasks 2-11 executed, as a numbered playbook (mirroring `new-anthropic-short.md`'s step numbering convention): pronunciation audit → voice sampling → full TTS generation → chapter-timing computation → composition build (9 chapters, referencing the chapter-content table from `docs/superpowers/specs/2026-07-31-samyak-longform-design.md`) → lint/inspect → preview → manual render → ffmpeg bookend assembly. Explicitly note (as the spec does) that this playbook has NO research step and NO narration-drafting step — the script is fixed.

- [ ] **Step 5: Add the new template's row to `.claude/skills/diy-yt-creator/SKILL.md`**

Read the file first, then add a row consistent with its existing table format, noting `templates/long-form/samyak/` as a 1920×1080 non-brand-swappable long-form template (distinct from the shorts family).

- [ ] **Step 6: Add a line to this repo's `README.md`**

In the "Want a different brand or look?" table (or a new adjacent "Long-form" subsection, matching whichever the existing table structure supports without breaking its Markdown), note `templates/long-form/samyak/` and its workflow command `archon workflow run create-samyak-longform --no-worktree`.

- [ ] **Step 7: Validate the new workflow and command files**

```bash
archon validate workflows create-samyak-longform
archon validate commands create-samyak-longform
```

Expected: both report valid, no schema errors.

- [ ] **Step 8: Commit**

```bash
git add .archon/workflows/create-samyak-longform.yaml \
        .archon/commands/create-samyak-longform.md \
        .claude/skills/diy-yt-creator/new-samyak-longform.md \
        .claude/skills/diy-yt-creator/SKILL.md \
        README.md
git commit -m "$(cat <<'EOF'
Add create-samyak-longform Archon workflow, command, and playbook

Co-Authored-By: Claude Sonnet 5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01QZWeedXiKG62F9k6EwEaLs
EOF
)"
```

---

## Task Order Rationale

Tasks 1-6 are strictly sequential (deps → content/assets → voice → timing math → real narration+timings → template shell — each depends on the previous). Tasks 7-10 are also sequential in practice because they all modify the same `templates/long-form/samyak/index.html` file, even though their chapter content is logically independent. Task 11 depends on all of 6-10 being lint-clean. Task 12 (the reproducibility workflow/playbook) is deliberately last — it documents a process that only makes sense to write down after that process has been proven to work end-to-end by producing the actual video.
