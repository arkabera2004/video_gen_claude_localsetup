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
