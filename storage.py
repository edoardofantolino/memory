"""Game persistence.

Current backend: a JSON Lines file (one game per line).
Only `save_game` is used by the app, so a Supabase backend can replace this
module later without touching the rest of the code.

NOTE: on hosting platforms with an ephemeral filesystem (e.g. Streamlit
Community Cloud) this file is lost at restart. That is acceptable for testing.
"""

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path

DATA_FILE = Path(__file__).parent / "data" / "games.jsonl"


def save_game(
    user_id: str,
    shown_words: list[str],
    entered_words: list[str],
    remembered_count: int,
    remembered_positions: list[int],
) -> dict:
    record = {
        "game_id": str(uuid.uuid4()),
        "user_id": user_id,
        "played_at": datetime.now(timezone.utc).isoformat(),
        "shown_words": shown_words,
        "entered_words": entered_words,  # only valid words; invented words are not saved
        "remembered_count": remembered_count,
        "remembered_positions": remembered_positions,
    }
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    with DATA_FILE.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")
    return record