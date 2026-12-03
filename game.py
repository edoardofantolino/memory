"""Pure game logic (no Streamlit, no I/O): easy to test and reuse."""

import random
import re
from dataclasses import dataclass

from words import WORDS

SEQUENCE_LENGTH = 15


def pick_words(n: int = SEQUENCE_LENGTH) -> list[str]:
    """Pick n distinct random words from the dictionary."""
    if n > len(WORDS):
        raise ValueError(f"Dictionary has only {len(WORDS)} words, need {n}")
    return random.sample(WORDS, n)


def parse_answer(text: str) -> list[str]:
    """Split the user's input on commas and/or whitespace, lowercase it."""
    return [w for w in re.split(r"[,\s]+", text.strip().lower()) if w]


@dataclass
class GameResult:
    entered_valid: list[str]      # distinct words that were in the sequence, in entry order
    remembered_positions: list[int]  # 1-based positions of the remembered words, sorted
    errors: int                   # misspelled / not shown / repeated words

    @property
    def remembered_count(self) -> int:
        return len(self.remembered_positions)


def evaluate(shown: list[str], answer_text: str) -> GameResult:
    """Score the answer.

    - Case-insensitive, exact spelling required.
    - Only the word matters, not the order in which it is typed.
    - A word typed more than once is counted once; the repeats are errors.
    - Words not in the sequence (invented / misspelled) are errors.
    """
    position_of = {w: i + 1 for i, w in enumerate(shown)}
    seen: set[str] = set()
    entered_valid: list[str] = []
    errors = 0

    for word in parse_answer(answer_text):
        if word in position_of and word not in seen:
            seen.add(word)
            entered_valid.append(word)
        else:
            errors += 1

    positions = sorted(position_of[w] for w in entered_valid)
    return GameResult(entered_valid, positions, errors)