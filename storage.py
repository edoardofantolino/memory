"""Supabase data access. Every call uses the logged-in user's session,
so Row Level Security guarantees each user only touches their own data."""

from supabase import Client


def save_game(
    client: Client,
    game_type: str,
    shown_items: list[str],
    entered_items: list[str],
    remembered_positions: list[int],
) -> str:
    """Save one game (and its shown items) in a single transaction. Returns the game id."""
    res = client.rpc(
        "save_game",
        {
            "p_shown_words": shown_items,
            "p_entered_words": entered_items,
            "p_remembered_positions": remembered_positions,
            "p_game_type": game_type,
        },
    ).execute()
    return res.data


def get_position_stats(client: Client, game_type: str) -> list[dict]:
    """One row per position: position, games_played, times_remembered, recall_rate."""
    res = (
        client.table("player_position_stats")
        .select("position, games_played, times_remembered, recall_rate")
        .eq("game_type", game_type)
        .order("position")
        .execute()
    )
    return res.data


def get_recent_games(client: Client, game_type: str, limit: int = 10) -> list[dict]:
    res = (
        client.table("games")
        .select("played_at, remembered_count")
        .eq("game_type", game_type)
        .order("played_at", desc=True)
        .limit(limit)
        .execute()
    )
    return res.data
