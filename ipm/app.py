"""
Step 7: Streamlit web app with 2 tabs.
  Tab 1 "Pest check": crop + stage + place in Karnataka + weather (the latest real week from NASA POWER,
        or typed in) -> risk as a traffic light, tips from our notes, confidence
  Tab 2 "Ask a question": ask in everyday words, get an answer ONLY from our documents, with citations

Run: streamlit run app.py
"""
import importlib
import os
import pandas as pd
import streamlit as st
import rag
import farm_ui as ui
from make_dataset import CROP_CALENDAR, STAGES
from predict import predict_risk, ipm_tips, latest_week_weather

# Karnataka districts, same points as the soil, water and climate modules: (latitude, longitude)
DISTRICTS = {
    "Mandya": (12.82, 76.76), "Mysuru": (12.12, 76.68), "Raichur": (15.77, 76.76),
    "Dharwad": (15.26, 75.25), "Belagavi": (15.81, 74.86), "Hassan": (13.31, 76.26),
    "Shivamogga": (13.69, 75.24), "Kalaburagi": (17.33, 76.83), "Bengaluru Rural": (13.07, 77.80),
}
AUTOMATIC, TYPED = "Get this week's weather for me", "I will type the weather"
SIGNAL = {"Low": "low", "Medium": "medium", "High": "high"}
ADVICE = {
    "Low": "This week's weather does not favour the main pests. Walk through your field once, as usual.",
    "Medium": "Pests may start to build up. Look at your plants closely in the next few days.",
    "High": "This weather suits pests. Check your field today, under the leaves and inside the stems.",
}
EXAMPLES = ["Worms are eating my maize", "My rice leaves are turning yellow", "White insects on my cotton",
            "When should I spray?", "How do I use neem?"]


@st.cache_resource(show_spinner="Getting ready (first visit only, about 30 seconds)...")
def load_search_model():
    """Load the embedding model ONCE for all users of the app."""
    return rag.get_embedder()


def notes_version():
    """Newest change time of the note files: it changes when the notes are edited or pushed."""
    folder = os.path.join(os.path.dirname(os.path.abspath(__file__)), "corpus")
    return max(os.path.getmtime(os.path.join(folder, f)) for f in os.listdir(folder))


@st.cache_resource(show_spinner="Reading the farming notes...")
def load_notes(version):
    """Re-read the notes (and their embeddings) whenever a note file changes.
    Without this, the running app would keep the old notes after a git push."""
    importlib.reload(rag)
    rag.EMBEDDER = load_search_model()
    rag.get_chunk_vectors()
    return version


@st.cache_data(ttl=3 * 3600, show_spinner=False)
def week_weather(lat, lon):
    """Weather of the latest 7 days for a place, kept for 3 hours."""
    return latest_week_weather(lat, lon)


def predictor_tab(lang="English"):
    """The pest-risk check (also used by the main app)."""
    ui.step(1, "Which crop do you grow?")
    crop = ui.picture_choice("Crop", CROP_CALENDAR, ui.CROP_NAMES, key="i_crop")
    ui.step(2, "How far has it grown?")
    stage = ui.picture_choice("Crop stage", STAGES, ui.STAGE_NAMES, key="i_stage", index=1)

    ui.step(3, "Where is your field?")
    district = st.selectbox("District in Karnataka", list(DISTRICTS), key="i_district")
    with st.container(key="i_place"):   # filled in from the district; the farmer can type the exact field instead
        lat = st.number_input("Latitude", -90.0, 90.0, DISTRICTS[district][0], step=0.01, key=f"i_lat_{district}")
        lon = st.number_input("Longitude", -180.0, 180.0, DISTRICTS[district][1], step=0.01, key=f"i_lon_{district}")
    st.caption("We fill these in from your district. If you know the exact numbers for your field, type them here.")
    place = district if (lat, lon) == DISTRICTS[district] else f"your field at {lat:.2f}, {lon:.2f}"

    ui.step(4, "What is the weather like?")
    source = st.radio("Weather", [AUTOMATIC, TYPED], key="i_source", horizontal=True, label_visibility="collapsed", width="stretch")
    if source == TYPED:
        c1, c2, c3 = st.columns(3)
        weather = {"temp": c1.number_input("Average temperature (°C)", -10.0, 50.0, 27.0, key="i_temp"),
                   "humidity": c2.number_input("Humidity (%)", 0.0, 100.0, 75.0, key="i_humidity",
                                               help="Dry air is below 50. Sticky, damp air is above 80."),
                   "rainfall": c3.number_input("Rain this week (mm)", 0.0, 1000.0, 20.0, key="i_rain")}

    if st.button("Check pest risk", type="primary", key="i_predict", width="stretch"):
        if source == AUTOMATIC:
            try:
                with st.spinner(f"Getting the weather for {place}..."):
                    weather = week_weather(lat, lon)
            except Exception:  # e.g. no internet
                st.error("We could not get the weather. Check your internet and try again, "
                         f"or choose “{TYPED}” in step 4.")
                return
        risk, confidence, probs = predict_risk(crop, stage, weather["temp"], weather["humidity"], weather["rainfall"])
        ui.signal(SIGNAL[risk], f"Pest risk for {ui.CROP_NAMES[crop].lower()}"
                  + (f" in {place}" if source == AUTOMATIC and place == district else ""), risk, ADVICE[risk])
        when = (f" from {pd.Timestamp(weather['from']):%d %b} to {pd.Timestamp(weather['to']):%d %b %Y}"
                if "from" in weather else "")
        at = f" for {place}" if source == AUTOMATIC else ""
        st.markdown(f"Weather used{at}{when}: **{weather['temp']:.0f} °C**, **{weather['humidity']:.0f}%** humidity, "
                    f"**{weather['rainfall']:.0f} mm** rain.")
        ui.draw_tips(ipm_tips(crop))
        with st.expander("More details"):
            st.write(f"Model confidence: **{confidence:.0%}**")
            st.bar_chart(pd.Series(probs).reindex(["Low", "Medium", "High"]))


def main():
    st.set_page_config(page_title="Pest Check - AgriBot", page_icon="🐛")
    ui.style("pest")
    ui.header("pest", "Pest Check", "Are pests or disease likely in your crop this week?")
    load_notes(notes_version())
    rag.EMBEDDER = load_search_model()
    tab1, tab2 = st.tabs(["Check my crop", "Ask a question"])
    with tab1:
        predictor_tab()
    with tab2:
        ui.draw_chat(rag.answer, EXAMPLES, "Type your pest question here")
    ui.note()


if __name__ == "__main__":   # Streamlit runs this file as __main__
    main()
