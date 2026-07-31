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
    # kokoro-tts.py / elevenlabs-tts.py write transcript.json as a flat list of
    # {word, start, end} entries, not {"words": [...]}. Normalize so
    # find_chapter_boundaries's dict-shaped contract still holds.
    if isinstance(transcript, list):
        transcript = {"words": transcript}
    chapter_openers = json.loads(chapters_path.read_text())

    boundaries = find_chapter_boundaries(transcript, chapter_openers)

    out_path = project_dir / "chapter-timings.json"
    out_path.write_text(json.dumps(boundaries, indent=2))
    print(json.dumps(boundaries))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
