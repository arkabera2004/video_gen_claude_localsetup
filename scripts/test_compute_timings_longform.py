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


def test_find_chapter_boundaries_resumes_after_repeated_word():
    """Mirrors the real production chapter-openers.json shape: "Samyak" is
    the first word of both chapter 2's and chapter 3's opener. A naive
    first-match-from-index-0 (or non-resuming) search would match chapter
    3's opener at the SAME (too-early) "Samyak" occurrence used for chapter
    2, instead of the later, correct one. This test only passes if the
    search actually resumes from the end of the previous match
    (search_from = found_at + len(norm_opener))."""
    transcript = {
        "words": [
            _word("Every", 0.40, 0.60),
            _word("month,", 0.60, 0.90),
            _word("finance", 0.95, 1.30),
            # Chapter 2 opener: "Samyak is an" at ~34.1s
            _word("Samyak", 34.10, 34.60),
            _word("is", 34.65, 34.80),
            _word("an", 34.80, 34.95),
            _word("AI-powered", 35.00, 35.70),
            _word("platform.", 35.75, 36.10),
            _word("It", 40.00, 40.20),
            _word("connects", 40.25, 40.60),
            _word("to", 40.65, 40.80),
            _word("your", 40.85, 41.00),
            _word("ERP.", 41.05, 41.40),
            # Chapter 3 opener: "Samyak connects directly" at ~55.6s —
            # a naive scan-from-0 would wrongly match "Samyak" at 34.10
            # (chapter 2's occurrence) followed by "connects" NOT
            # immediately after it (there's "is an AI-powered platform.
            # It" in between), so a truly naive implementation would fail
            # to find the 3-word sequence there at all and either raise or
            # (if it only matched the first word "Samyak") return 34.10 —
            # too early either way. The correct resumed search must land
            # on the real, later occurrence.
            _word("Samyak", 55.60, 56.05),
            _word("connects", 56.10, 56.55),
            _word("directly", 56.60, 57.10),
        ],
    }
    openers = [
        ["Every", "month,", "finance"],
        ["Samyak", "is", "an"],
        ["Samyak", "connects", "directly"],
    ]
    boundaries = find_chapter_boundaries(transcript, openers)
    assert boundaries == [0.40, 34.10, 55.60]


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
    test_find_chapter_boundaries_resumes_after_repeated_word()
    test_find_chapter_boundaries_raises_on_missing_opener()
    print("OK")
