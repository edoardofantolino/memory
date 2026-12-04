"""Pure game logic (no Streamlit, no I/O): easy to test and reuse.

Games and levels are defined in GAMES below. To add a level, add one
GameConfig entry: no other code change is needed.
"""

import random
import re
from dataclasses import dataclass, field

from words import WORDS

SEQUENCE_LENGTH = 15  # length of the words game (kept for backward compatibility)


@dataclass(frozen=True)
class GameConfig:
    key: str                 # stored in the database as game_type: NEVER change it once used
    title: str               # shown in the UI
    item_plural: str         # "words" / "numbers"
    kind: str                # "words" or "numbers"
    length: int              # how many items are shown
    seconds_per_item: float  # how long each item stays on screen
    ordered: bool            # True: an item only counts in the right position
    min_value: int = 0       # numbers only: smallest value (included)
    max_value: int = 99      # numbers only: largest value (included)
    zones: tuple = ()        # optional ((label, first_pos, last_pos), ...) for the stats page

    @property
    def intro(self) -> str:
        s = f"{self.seconds_per_item:g}"
        if self.kind == "numbers":
            return (
                f"You will see {self.length} numbers, one at a time, each for {s} seconds. "
                "Then type them in the same order."
            )
        return (
            f"You will see {self.length} words, one at a time, each for {s} seconds. "
            "Try to remember as many as you can!"
        )


GAMES: dict[str, GameConfig] = {
    "words": GameConfig(
        key="words",
        title="15 Words",
        item_plural="words",
        kind="words",
        length=15,
        seconds_per_item=3,
        ordered=False,
        zones=(("Start (1-5)", 1, 5), ("Middle (6-10)", 6, 10), ("End (11-15)", 11, 15)),
    ),
    "numbers": GameConfig(
        key="numbers",
        title="5 Numbers",
        item_plural="numbers",
        kind="numbers",
        length=5,
        seconds_per_item=3,
        ordered=True,
        min_value=0,
        max_value=99,
    ),
    # Example of a harder level: uncomment it, nothing else to change.
    # "numbers_hard": GameConfig(
    #     key="numbers_hard", title="7 Numbers (0-999)", item_plural="numbers",
    #     kind="numbers", length=7, seconds_per_item=3, ordered=True,
    #     min_value=0, max_value=999,
    # ),
}

# Sanity checks on the configuration.
for _k, _c in GAMES.items():
    assert _k == _c.key, f"GAMES key mismatch: {_k} != {_c.key}"
    if _c.kind == "words":
        assert _c.length <= len(WORDS), f"{_k}: not enough words in the dictionary"
    else:
        assert _c.max_value - _c.min_value + 1 >= _c.length, f"{_k}: value range too small"


@dataclass
class GameResult:
    entered_valid: list[str]         # items to save as "entered"
    remembered_positions: list[int]  # 1-based positions that scored, sorted
    errors: int                      # wrong entries
    entered_by_position: list[str | None] = field(default_factory=list)  # numbers: box by box

    @property
    def remembered_count(self) -> int:
        return len(self.remembered_positions)


# ---------- generating a sequence ----------
def pick_words(n: int = SEQUENCE_LENGTH) -> list[str]:
    """Pick n distinct random words from the dictionary."""
    if n > len(WORDS):
        raise ValueError(f"Dictionary has only {len(WORDS)} words, need {n}")
    return random.sample(WORDS, n)


def pick_numbers(n: int, min_value: int, max_value: int) -> list[str]:
    """Pick n distinct random integers in [min_value, max_value] (both included)."""
    return [str(v) for v in random.sample(range(min_value, max_value + 1), n)]


def pick_items(cfg: GameConfig) -> list[str]:
    if cfg.kind == "numbers":
        return pick_numbers(cfg.length, cfg.min_value, cfg.max_value)
    return pick_words(cfg.length)


# ---------- words game (unchanged behaviour) ----------
def parse_answer(text: str) -> list[str]:
    """Split the user's input on commas and/or whitespace, lowercase it."""
    return [w for w in re.split(r"[,\s]+", text.strip().lower()) if w]


def evaluate(shown: list[str], answer_text: str) -> GameResult:
    """Score the words game.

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


# ---------- numbers game ----------
def evaluate_numbers(shown: list[str], entries: list[int | None]) -> GameResult:
    """Score the numbers game: box i must contain the i-th number shown.

    - Order counts: a right number in the wrong box scores nothing.
    - An empty box simply scores nothing (it is not counted as an error).
    - A filled box with the wrong number is an error.
    """
    positions: list[int] = []
    entered_valid: list[str] = []
    by_position: list[str | None] = []
    errors = 0

    for i, shown_item in enumerate(shown):
        entry = entries[i] if i < len(entries) else None
        if entry is None:
            by_position.append(None)
            continue
        value = str(int(entry))
        by_position.append(value)
        entered_valid.append(value)
        if value == shown_item:
            positions.append(i + 1)
        else:
            errors += 1

    return GameResult(entered_valid, positions, errors, by_position)
