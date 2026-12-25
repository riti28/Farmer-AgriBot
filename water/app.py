"""
Step 6: Streamlit app for WATER CONSERVATION with 2 tabs.
  Tab 1 "Water check": crop + stage + 14 days of daily weather (the latest real days
        from NASA POWER, or a past week) -> LSTM -> Low/Medium/High as a traffic light, recommendation
  Tab 2 "Ask a question": the shared chatbot (answers only from our notes, with citations)

Run (from the repo root): streamlit run water/app.py
"""
import os
import sys
import pandas as pd
import streamlit as st

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))   # repo root, so "chatbot" can be imported
sys.path.insert(0, HERE)                    # this folder, so "predict" can be imported
from chatbot import farm_ui as ui
from chatbot.chat_ui import chat_tab
from chatbot.modules import fresh_import

# this folder's code; imported again automatically after a git push changes it
predict = fresh_import(HERE, ["fetch_data", "make_dataset", "predict"])

LATEST, PAST = "The last 14 days", "An older week (2015 to 2024)"


def prediction_card(crop, district, label):
    advice = {
        "Low": "Check the soil near the roots before you water. If it is still moist, wait and check again.",
        "Medium": "Check how moist the soil is near the roots, and plan your next watering.",
        "High": "Check the soil near the roots today. If it is dry, water this field first.",
    }
    ui.signal(label.lower(), f"Water need for {crop.lower()} in {district}", label, advice[label])


@st.cache_data(ttl=3 * 3600, show_spinner=False)
def latest_days(district):
    """The latest 14 days of weather, kept for 3 hours."""
    return predict.latest_days(district)


def predictor_tab(lang="English"):
    """The water-need check (also used by the main app).
    The LSTM reads 14 days of daily weather: the latest days (live) or a past week."""
    ui.step(1, "Which crop do you grow?")
    crop = ui.picture_choice("Crop", predict.CROPS, ui.CROP_NAMES, key="w_crop")
    ui.step(2, "How far has it grown?")
    stage = ui.picture_choice("Crop stage", predict.STAGES, ui.STAGE_NAMES, key="w_stage", index=2)
    ui.step(3, "Where is your field?")
    district = st.selectbox("District in Karnataka", list(predict.DISTRICTS), key="w_district")
    ui.step(4, "Which weather should we use?")
    source = st.radio("Weather", [LATEST, PAST], horizontal=True, key="w_source", label_visibility="collapsed", width="stretch")
    if source == PAST:
        c1, c2 = st.columns(2)
        year = c1.selectbox("Year", list(range(2024, 2014, -1)), key="w_year")
        week = c2.slider("Week of the year (1 is the start of January)", 1, 52, 30, key="w_week")

    if st.button("Check water need", type="primary", key="w_predict", width="stretch"):
        if source == PAST:
            days = predict.past_days(district, year, week)
        else:
            try:
                with st.spinner(f"Getting the weather for {district}..."):
                    days = latest_days(district)
            except Exception:  # e.g. no internet
                st.error("We could not get the weather. Check your internet and try again, "
                         f"or choose “{PAST}” in step 4.")
                return
        label, *_ = predict.irrigation_need(crop, stage, days)
        prediction_card(ui.CROP_NAMES[crop], district, label)
        start, end = pd.Timestamp(days["date"].iloc[0]), pd.Timestamp(days["date"].iloc[-1])
        st.markdown(f"Weather used from {start:%d %b} to {end:%d %b %Y}: **{days['PRECTOTCORR'].sum():.0f} mm** of rain in 14 days.")
        with st.expander("More details"):
            st.caption("Rain each day, and how much water the sun and wind take away (ET0). "
                       "An LSTM neural network reads these 14 days.")
            chart = days.set_index("date")[["PRECTOTCORR", "et0"]].rename(columns={"PRECTOTCORR": "rain (mm/day)",
                                                                                   "et0": "ET0 (mm/day)"})
            st.bar_chart(chart, stack=False)


def main():
    st.set_page_config(page_title="Water Check - AgriBot", page_icon="💧")
    ui.style("water")
    ui.header("water", "Water Check", "Does your crop need water this week?")
    tab1, tab2 = st.tabs(["Check my crop", "Ask a question"])
    with tab1:
        predictor_tab()
    with tab2:
        chat_tab()
    ui.note()


if __name__ == "__main__":   # Streamlit runs this file as __main__
    main()
