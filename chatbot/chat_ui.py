"""
The shared "Ask a question" chat tab, used by every app (soil, water, climate and the integrated app).
Answers come ONLY from the notes in chatbot/corpus, with [1][2][3] citations.
"""
import importlib
import os
import sys
import streamlit as st
from chatbot import farm_ui as ui
from chatbot import rag

EXAMPLES = ["Worms are eating my maize", "My rice leaves are turning yellow", "How do I save water in paddy?",
            "My soil is salty", "The monsoon is late, what can I sow?"]


@st.cache_resource(show_spinner="Getting ready (first visit only, about 30 seconds)...")
def load_model():
    """Load the embedding model ONCE for all users."""
    return rag.get_embedder()


@st.cache_resource(show_spinner="Reading the farming notes...")
def load_notes(version):
    """Re-read the notes whenever a note file changes (a git push of .txt files does not restart the app)."""
    sys.modules[rag.__name__] = rag   # Streamlit forgets changed modules after a git push; reload() needs it
    importlib.reload(rag)
    rag.EMBEDDER = load_model()
    rag.get_chunk_vectors()
    return version


def load_chatbot():
    folder = rag.CORPUS_DIR
    load_notes(max(os.path.getmtime(os.path.join(folder, f)) for f in os.listdir(folder)))
    rag.EMBEDDER = load_model()
    return rag


def show_disclaimer(lang="English"):
    ui.note()


def chat_tab(lang="English"):
    """Draw the chat: history, questions to tap and the question box."""
    load_chatbot()
    ui.draw_chat(rag.answer, EXAMPLES, "Type your farming question here")


def tips(query, k=3):
    """Top passages from the shared corpus for a predictor's result (used as 'tips')."""
    load_chatbot()
    seen, out = set(), []
    for hit in rag.search(query, k=k):
        if hit["score"] >= rag.THRESHOLD and hit["text"] not in seen:
            seen.add(hit["text"])
            out.append(hit)
    return out


def show_tips(query, lang="English"):
    ui.draw_tips(tips(query))
