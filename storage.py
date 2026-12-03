"""Supabase data access. Every call uses the logged-in user's session,
so Row Level Security guarantees each user only touches their own data."""

from supabase import Client


def save_game(
    client: Client,
    shown_words: list[str],
    entered_words: list[str],
    remembered_positions: list[int],
) -> str:
    """Save one game (and its 15 words) in a single transaction. Returns the game id."""
    res = client.rpc(
        "save_game",
        {
            "p_shown_words": shown_words,
            "p_entered_words": entered_words,  # valid words only; invented words are not saved
            "p_remembered_positions": remembered_positions,
        },
    ).execute()
    return res.data


def get_position_stats(client: Client) -> list[dict]:
    """One row per position: position, games_played, times_remembered, recall_rate."""
    res = (
        client.table("player_position_stats")
        .select("position, games_played, times_remembered, recall_rate")
        .order("position")
        .execute()
    )
    return res.data


def get_recent_games(client: Client, limit: int = 10) -> list[dict]:
    res = (
        client.table("games")
        .select("played_at, remembered_count")
        .order("played_at", desc=True)
        .limit(limit)
        .execute()
    )
    return res.data
