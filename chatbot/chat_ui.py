"""
The shared "Ask AgriBot" chat tab, used by every app (soil, water, climate and the integrated app).
Answers come ONLY from the notes in chatbot/corpus, with [1][2][3] citations.
"""
import importlib
import os
import streamlit as st
from chatbot import rag
from chatbot.kannada import t

DISCLAIMER = "Not an agronomist. No yield guarantee. Consult your local KVK/agriculture officer."


@st.cache_resource(show_spinner="Loading the search model (first visit only, ~30 s)...")
def load_model():
    """Load the embedding model ONCE for all users."""
    return rag.get_embedder()


@st.cache_resource(show_spinner="Reading the notes...")
def load_notes(version):
    """Re-read the notes whenever a note file changes (a git push of .txt files does not restart the app)."""
    importlib.reload(rag)
    rag.EMBEDDER = load_model()
    rag.get_chunk_vectors()
    return version


def load_chatbot():
    folder = rag.CORPUS_DIR
    load_notes(max(os.path.getmtime(os.path.join(folder, f)) for f in os.listdir(folder)))
    rag.EMBEDDER = load_model()
    return rag


def language_toggle():
    """English / Kannada switch for the labels (in the sidebar)."""
    return st.sidebar.radio("Language / ಭಾಷೆ", ["English", "ಕನ್ನಡ"], horizontal=True)


def show_disclaimer(lang):
    text = DISCLAIMER if lang == "English" else DISCLAIMER + "  \n" + t(DISCLAIMER, lang)
    st.warning(text)


def chat_tab(lang):
    """Draw the chat: history, topic suggestion buttons and the question box."""
    load_chatbot()
    if "chat" not in st.session_state:
        st.session_state.chat = []  # list of (role, text) pairs

    st.caption(t("Ask in everyday English words, e.g. *my soil is salty* or *monsoon is late, what to sow?* "
                 "(answers are in English).", lang))
    for role, text in st.session_state.chat:
        st.chat_message(role).markdown(text)

    # "Not in my documents" -> show 3 closest topics as buttons; a click asks that topic
    clicked = None
    for i, topic in enumerate(st.session_state.get("suggestions", [])):
        if st.button(f"🔎 {topic}", key=f"suggestion_{len(st.session_state.chat)}_{i}"):
            clicked = topic

    question = st.chat_input(t("Ask a farming question", lang)) or clicked
    if question:
        result = rag.answer(question)
        text = result["text"]
        if result["sources"]:
            text += f"\n\n**{t('Sources', lang)}:**  \n" + "  \n".join(  # "  \n" = line break
                f"[{n}] [{s['title']}]({s['url']}) - {s['org']} (score {s['score']})"
                for n, s in enumerate(result["sources"], start=1))
        if result["suggestions"]:
            text += "\n\n**" + t("Topics we cover that may help (click one below):", lang) + "**"
        st.session_state.suggestions = result["suggestions"]
        st.session_state.chat += [("user", question), ("assistant", text)]
        st.rerun()


def tips(query, k=3):
    """Top passages from the shared corpus for a predictor's result (used as 'tips')."""
    load_chatbot()
    seen, out = set(), []
    for hit in rag.search(query, k=k):
        if hit["score"] >= rag.THRESHOLD and hit["text"] not in seen:
            seen.add(hit["text"])
            out.append(hit)
    return out


def show_tips(query, lang):
    st.subheader(t("Tips from our documents", lang))
    for tip in tips(query):
        st.markdown(f"{tip['text']}  \n{t('Source', lang)}: [{tip['title']} - {tip['org']}]({tip['url']})")
