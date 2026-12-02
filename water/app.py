"""
Step 6: Streamlit app for WATER CONSERVATION with 2 tabs.
  Tab 1 "Irrigation Need Predictor": crop + stage + 14 days of daily weather (the latest real days
        from NASA POWER, or a past week) -> LSTM -> Low/Medium/High, confidence, water numbers, tips
  Tab 2 "Ask AgriBot": the shared chatbot (answers only from our notes, with citations)

Run (from the repo root): streamlit run water/app.py
"""
import os
import sys
import pandas as pd
import streamlit as st

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))   # repo root, so "chatbot" can be imported
sys.path.insert(0, HERE)                    # this folder, so "predict" can be imported
from chatbot.chat_ui import chat_tab, show_disclaimer, show_tips
from chatbot.kannada import pretty, t
from chatbot.modules import fresh_import

# this folder's code; imported again automatically after a git push changes it
predict = fresh_import(HERE, ["fetch_data", "make_dataset", "predict"])

COLOUR = {"Low": "green", "Medium": "orange", "High": "red"}
TIP_QUERY = {"rice": "save water in paddy alternate wetting and drying",
             "sugarcane": "save water in sugarcane drip trash mulching",
             "cotton": "drip irrigation furrow irrigation cotton water",
             "maize": "critical stages maize irrigation water",
             "ragi": "mulching in-situ moisture conservation dry spell"}


def predictor_tab(lang):
    """The irrigation-need predictor (also used by the integrated app).
    The LSTM reads 14 days of daily weather: the latest days (live) or a past week."""
    c1, c2, c3 = st.columns(3)
    crop = c1.selectbox("Crop", list(predict.CROPS), format_func=lambda v: pretty(v, lang), key="w_crop")
    stage = c2.selectbox("Crop stage", predict.STAGES, index=2, format_func=lambda v: pretty(v, lang), key="w_stage")
    district = c3.selectbox("District", list(predict.DISTRICTS), key="w_district")

    source = st.radio("Weather", ["Latest 14 days (NASA POWER, live)", "A past week (2015-2024 data)"],
                      horizontal=True, key="w_source")
    if source.startswith("A past"):
        c1, c2 = st.columns(2)
        year = c1.selectbox("Year", list(range(2024, 2014, -1)), key="w_year")
        week = c2.slider("Week of the year (1 = first week of January)", 1, 52, 30, key="w_week")
        days = predict.past_days(district, year, week)
    else:
        if st.button("Load the latest 14 days for this district", key="w_load"):
            try:
                st.session_state.water_days = (district, predict.latest_days(district))
            except Exception as error:  # e.g. no internet
                st.error(f"Could not load live data: {error}")
        saved = st.session_state.get("water_days")
        days = saved[1] if saved and saved[0] == district else None
        if days is None:
            st.info("Click the button to load the latest weather.")
            return

    st.caption(f"Weather from {pd.Timestamp(days['date'].iloc[0]).date()} to {pd.Timestamp(days['date'].iloc[-1]).date()} "
               "(the model reads all 14 days; the water numbers use the last 7)")
    chart = days.set_index("date")[["PRECTOTCORR", "et0"]].rename(columns={"PRECTOTCORR": "rain (mm/day)",
                                                                           "et0": "ET0 (mm/day)"})
    st.bar_chart(chart, stack=False)

    if st.button("Predict", type="primary", key="w_predict"):
        label, confidence, probs, numbers = predict.irrigation_need(crop, stage, days)
        st.subheader(f"Irrigation need: :{COLOUR[label]}[{label}]")
        st.write(f"Model confidence (LSTM neural network): **{confidence:.0%}**")
        st.write(f"Crop water need in the last 7 days: **{numbers['etc_mm']} mm** "
                 f"(ET0 {numbers['et0_mm']} mm × Kc {predict.kc_for(crop, stage):.2f}); rain {numbers['rain_mm']} mm; "
                 f"rain does not cover about **{numbers['net_need_mm']} mm**.")
        st.caption("Probability of each class")
        st.bar_chart(pd.Series(probs).reindex(["Low", "Medium", "High"]))
        show_tips(TIP_QUERY[crop], lang)


def main():
    st.set_page_config(page_title="AgriBot - Water Conservation", page_icon="💧")
    lang = "English"   # the app is English only
    st.title("💧 " + t("Farmer AgriBot", lang) + " - " + t("Water Conservation", lang))
    show_disclaimer(lang)
    tab1, tab2 = st.tabs([t("Irrigation Need Predictor", lang), t("Ask AgriBot", lang)])
    with tab1:
        predictor_tab(lang)
    with tab2:
        chat_tab(lang)


if __name__ == "__main__":   # Streamlit runs this file as __main__
    main()
