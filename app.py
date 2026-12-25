"""
Farmer AgriBot - the INTEGRATED app with all 4 parts of the group project:
  IPM (ipm/), Soil Health (soil/), Water Conservation (water/), Climate Resilience (climate/)
The front page has one big button for each check; every page has the same menu at the top.
"Ask a question" is ONE shared chat (chatbot/) for all modules.

Run (from the repo root): streamlit run app.py
"""
import os
import sys
import streamlit as st

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from chatbot import farm_ui as ui
from chatbot.chat_ui import chat_tab, load_model
from chatbot.modules import load_module   # imports ipm/, soil/, water/, climate/ side by side


def code_version():
    """Newest change time of the code and models: it changes after a git push."""
    times = [os.path.getmtime(os.path.join(ROOT, folder, sub, name))
             for folder in ["ipm", "soil", "water", "climate", "chatbot"] for sub in ["", "models"]
             if os.path.isdir(os.path.join(ROOT, folder, sub))
             for name in os.listdir(os.path.join(ROOT, folder, sub))
             if name.endswith((".py", ".onnx", ".json", ".joblib"))]
    return max(times)


@st.cache_resource(show_spinner="Getting ready (first visit only)...")
def load_all(version):
    """Import the 4 modules once; load them again when their code or models change (version)."""
    modules = {name: load_module(name, "app") for name in ["ipm", "soil", "water", "climate"]}
    modules["ipm"].rag.EMBEDDER = load_model()     # IPM's own rag.py shares the same embedding model
    return modules


# page: (title, question, button on the front page, name in the menu, picture and colour)
CHECKS = {
    "pest-check": ("Pest Check", "Are pests or disease likely in your crop this week?", "Check pests", "Pests", "pest"),
    "soil-check": ("Soil Check", "Which crop suits your soil and rain?", "Check soil", "Soil", "soil"),
    "water-check": ("Water Check", "Does your crop need water this week?", "Check water", "Water", "water"),
    "weather-check": ("Weather Check", "Which crops suit the rain and heat in your district?", "Check weather", "Weather", "weather"),
    "ask": ("Ask a Question", "Ask about pests, soil, water or weather in your own words.", "Ask now", "Ask", "ask"),
}
MODULE = {"pest-check": "ipm", "soil-check": "soil", "water-check": "water", "weather-check": "climate"}


def menu(current):
    """The same row of buttons on every page, with the open page filled in."""
    items = [("home", "Home", "rice")] + [(name, check[3], check[4]) for name, check in CHECKS.items()]
    st.html("<style>" + "".join(f".st-key-menu_{name} a {{ --pic:{ui.picture_url(picture)}; }}" for name, _, picture in items)
            + f".st-key-menu_{current} a {{ background:var(--field) !important; }}"
              f".st-key-menu_{current} a p {{ color:#fff !important; }}"
              f".st-key-menu_{current} a::before {{ background-color:#fff; border-radius:50%; background-size:75%; }}</style>")
    with st.container(key="farm_menu", horizontal=True):
        for name, label, _ in items:
            with st.container(key=f"menu_{name}"):
                st.page_link(PAGES[name], label=label, width="stretch")


def home():
    ui.style("home")
    st.session_state.open_page = "home"
    ui.header("home", "My Farm Helper", "Quick checks for your crop, for farmers in Karnataka")
    st.subheader("What do you want to check today?")
    places = [*st.columns(2), *st.columns(2), st]   # 2 rows of 2, then one wide
    for place, (name, (title, question, button, _, picture)) in zip(places, CHECKS.items()):
        with place.container(key=f"tile_{name}"):
            st.html(f"<style>.st-key-tile_{name} {{ --tile:{ui.FIELDS[picture]}; }}</style>")
            st.html(f'<div class="tile">{ui.picture(picture)}<div><h2>{title}</h2><p>{question}</p></div></div>')
            st.page_link(PAGES[name], label=button, width="stretch")
    ui.note()


def check_page(name):
    """A page function for one of the CHECKS."""
    def page():
        title, question, _, _, picture = CHECKS[name]
        ui.style(picture)
        if st.session_state.get("open_page") != name:   # a newly opened page starts at the top
            st.container(key="to_top").html("<script>document.querySelector('.stMain').scrollTo(0, 0)</script>",
                                            unsafe_allow_javascript=True)
        st.session_state.open_page = name
        menu(name)
        ui.header(picture, title, question)
        if name == "ask":
            chat_tab()
        else:
            load_all(code_version())[MODULE[name]].predictor_tab()
        ui.note()
    page.__name__ = name.replace("-", "_")
    return page


st.set_page_config(page_icon="🌾")
PAGES = {"home": st.Page(home, title="My Farm Helper - AgriBot", default=True)}
for name, check in CHECKS.items():
    PAGES[name] = st.Page(check_page(name), title=f"{check[0]} - AgriBot", url_path=name)
st.navigation(list(PAGES.values()), position="hidden").run()
