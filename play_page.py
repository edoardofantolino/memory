"""Play page: one generic flow for every game/level defined in game.GAMES.
select game -> memorize -> input -> result"""

import time

import streamlit as st

from auth import get_client
from game import GAMES, GameConfig, GameResult, evaluate, evaluate_numbers, pick_items
from storage import save_game

if "phase" not in st.session_state:
    st.session_state.phase = "start"
# A session left over from an older version of the app (or an incomplete one): start clean.
if st.session_state.phase != "start" and not (
    "game_key" in st.session_state and "sequence" in st.session_state
):
    st.session_state.phase = "start"


def go(phase: str) -> None:
    st.session_state.phase = phase


def start_game(game_key: str) -> None:
    cfg = GAMES[game_key]
    st.session_state.game_key = game_key
    st.session_state["sequence"] = pick_items(cfg)
    st.session_state.result = None
    st.session_state.save_error = None
    go("memorize")


def finish(cfg: GameConfig, items: list[str], result: GameResult) -> None:
    try:
        save_game(get_client(), cfg.key, items, result.entered_valid, result.remembered_positions)
    except Exception as e:  # noqa: BLE001 - the user still sees the result
        st.session_state.save_error = str(e)
    st.session_state.result = result
    go("result")
    st.rerun()


def dots_html(active: int | None, total: int) -> str:
    """Circular indicators; only the one at index `active` is highlighted."""
    dots = []
    for i in range(total):
        color = "#4f46e5" if i == active else "transparent"
        border = "#4f46e5" if i == active else "#9ca3af"
        dots.append(
            f'<span style="display:inline-block;width:18px;height:18px;margin:0 5px;'
            f'border-radius:50%;background:{color};border:2px solid {border};"></span>'
        )
    return f'<div style="text-align:center;margin-top:1.5rem;">{"".join(dots)}</div>'


def item_html(item: str) -> str:
    return (
        '<div style="text-align:center;font-size:4rem;font-weight:700;'
        f'padding:3rem 0;">{item}</div>'
    )


phase = st.session_state.phase

if phase == "start":
    st.title("🧠 Memory games")
    keys = list(GAMES)
    last = st.session_state.get("game_key", keys[0])
    selected = st.selectbox(
        "Choose a game",
        keys,
        index=keys.index(last) if last in keys else 0,
        format_func=lambda k: GAMES[k].title,
    )
    st.write(GAMES[selected].intro)
    st.button("Start", type="primary", on_click=start_game, args=(selected,))

else:
    cfg = GAMES[st.session_state.game_key]
    items = st.session_state["sequence"]
    st.title(f"🧠 {cfg.title}")

    if phase == "memorize":
        # Server-side loop. Do not interact with the page while it runs.
        item_slot = st.empty()
        dots_slot = st.empty()
        for i, item in enumerate(items):
            item_slot.markdown(item_html(item), unsafe_allow_html=True)
            dots_slot.markdown(dots_html(i, cfg.length), unsafe_allow_html=True)
            time.sleep(cfg.seconds_per_item)
        go("input")
        st.rerun()

    elif phase == "input":
        if cfg.kind == "numbers":
            st.write("Write the numbers in the same order they were shown. One box per number.")
            with st.form("answer_form"):
                entries = []
                for i, col in enumerate(st.columns(cfg.length)):
                    with col:
                        entries.append(
                            st.number_input(
                                f"#{i + 1}", min_value=0, step=1, value=None,
                                format="%d", key=f"num_{i}",
                            )
                        )
                submitted = st.form_submit_button("Confirm", type="primary")
            if submitted:
                finish(cfg, items, evaluate_numbers(items, [None if v is None else int(v) for v in entries]))
        else:
            st.write("Write the words you remember, separated by a comma or a space.")
            with st.form("answer_form"):
                answer = st.text_input("Your words", placeholder="e.g. dog, cat book")
                submitted = st.form_submit_button("Confirm", type="primary")
            if submitted:
                finish(cfg, items, evaluate(items, answer))

    elif phase == "result":
        result = st.session_state.result
        remembered = set(result.remembered_positions)
        if cfg.ordered:
            st.header(f"You got {result.remembered_count} {cfg.item_plural} right out of {cfg.length}!")
            st.caption("Order counts: a number only scores in the position where it was shown.")
            if result.remembered_count == cfg.length:
                st.success("Perfect sequence! 🎉")
        else:
            st.header(f"You remembered {result.remembered_count} {cfg.item_plural} out of {cfg.length}!")
            if result.errors:
                st.caption(f"Wrong or repeated entries: {result.errors}")
        if st.session_state.get("save_error"):
            st.warning(f"Your game could not be saved: {st.session_state.save_error}")

        if cfg.ordered:
            st.write("Shown vs. your answers:")
            for pos, (shown, given) in enumerate(zip(items, result.entered_by_position), start=1):
                mark = "✅" if pos in remembered else "❌"
                st.write(f"{mark} {pos}. shown **{shown}** · you wrote {given if given is not None else '—'}")
        else:
            st.write(f"The {cfg.item_plural} were:")
            for pos, shown in enumerate(items, start=1):
                st.write(f"{'✅' if pos in remembered else '❌'} {pos}. {shown}")

        left, right = st.columns(2)
        left.button("Play again", type="primary", on_click=start_game, args=(cfg.key,))
        right.button("Choose another game", on_click=go, args=("start",))
