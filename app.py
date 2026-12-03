"""15 Words - memory game. Run with: streamlit run app.py"""

import time
import uuid

import streamlit as st

from game import SEQUENCE_LENGTH, evaluate, pick_words
from storage import save_game

SECONDS_PER_WORD = 3

st.set_page_config(page_title="15 Words", page_icon="🧠", layout="centered")

# ---------- session state ----------
if "user_id" not in st.session_state:
    # Placeholder anonymous id; replace with real user identification later.
    st.session_state.user_id = str(uuid.uuid4())
if "phase" not in st.session_state:
    st.session_state.phase = "start"  # start -> memorize -> input -> result


def go(phase: str) -> None:
    st.session_state.phase = phase


def start_game() -> None:
    st.session_state.words = pick_words()
    st.session_state.result = None
    go("memorize")


# ---------- UI helpers ----------
def dots_html(active: int | None) -> str:
    """15 circular indicators; only the one at index `active` is highlighted."""
    dots = []
    for i in range(SEQUENCE_LENGTH):
        color = "#4f46e5" if i == active else "transparent"
        border = "#4f46e5" if i == active else "#9ca3af"
        dots.append(
            f'<span style="display:inline-block;width:18px;height:18px;margin:0 5px;'
            f'border-radius:50%;background:{color};border:2px solid {border};"></span>'
        )
    return f'<div style="text-align:center;margin-top:1.5rem;">{"".join(dots)}</div>'


def word_html(word: str) -> str:
    return (
        '<div style="text-align:center;font-size:4rem;font-weight:700;'
        f'padding:3rem 0;">{word}</div>'
    )


# ---------- phases ----------
st.title("🧠 15 Words")
phase = st.session_state.phase

if phase == "start":
    st.write(
        f"You will see {SEQUENCE_LENGTH} words, one at a time, "
        f"each for {SECONDS_PER_WORD} seconds. Try to remember as many as you can!"
    )
    st.button("Start", type="primary", on_click=start_game)

elif phase == "memorize":
    # Phase 1: server-side loop. Do not interact with the page while it runs.
    word_slot = st.empty()
    dots_slot = st.empty()
    for i, word in enumerate(st.session_state.words):
        word_slot.markdown(word_html(word), unsafe_allow_html=True)
        dots_slot.markdown(dots_html(i), unsafe_allow_html=True)
        time.sleep(SECONDS_PER_WORD)
    go("input")
    st.rerun()

elif phase == "input":
    st.write("Write the words you remember, separated by a comma or a space.")
    with st.form("answer_form"):
        answer = st.text_input("Your words", placeholder="e.g. dog, cat book")
        submitted = st.form_submit_button("Confirm", type="primary")
    if submitted:
        shown = st.session_state.words
        result = evaluate(shown, answer)
        save_game(
            user_id=st.session_state.user_id,
            shown_words=shown,
            entered_words=result.entered_valid,
            remembered_count=result.remembered_count,
            remembered_positions=result.remembered_positions,
        )
        st.session_state.result = result
        go("result")
        st.rerun()

elif phase == "result":
    result = st.session_state.result
    st.header(f"You remembered {result.remembered_count} words out of {SEQUENCE_LENGTH}!")
    if result.errors:
        st.caption(f"Wrong or repeated entries: {result.errors}")
    st.write("The words were:")
    remembered = set(result.remembered_positions)
    for pos, word in enumerate(st.session_state.words, start=1):
        st.write(f"{'✅' if pos in remembered else '❌'} {pos}. {word}")
    st.button("Play again", type="primary", on_click=start_game)