"""
Step 6: Streamlit app for WATER CONSERVATION with 2 tabs.
  Tab 1 "Irrigation Need Predictor": crop + stage + this week's weather (typed in, or the latest
        real week for a district from NASA POWER) -> Low/Medium/High, confidence, water numbers, tips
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
import predict

COLOUR = {"Low": "green", "Medium": "orange", "High": "red"}
TIP_QUERY = {"rice": "save water in paddy alternate wetting and drying",
             "sugarcane": "save water in sugarcane drip trash mulching",
             "cotton": "drip irrigation furrow irrigation cotton water",
             "maize": "critical stages maize irrigation water",
             "ragi": "mulching in-situ moisture conservation dry spell"}


def predictor_tab(lang):
    """The irrigation-need predictor (also used by the integrated app)."""
    c1, c2, c3 = st.columns(3)
    crop = c1.selectbox(t("Crop", lang), list(predict.CROPS), format_func=lambda v: pretty(v, lang), key="w_crop")
    stage = c2.selectbox(t("Crop stage", lang), predict.STAGES, index=2, format_func=lambda v: pretty(v, lang), key="w_stage")
    district = c3.selectbox(t("District", lang), list(predict.DISTRICTS), format_func=lambda v: t(v, lang), key="w_district")

    if "water_weather" not in st.session_state:   # typical monsoon-week values to start with
        st.session_state.water_weather = {"tmax": 30.0, "tmin": 21.0, "humidity": 75.0, "wind": 2.5,
                                          "radiation": 17.0, "rain_mm": 20.0, "rain_prev_week": 15.0, "dry_days": 3}
    if st.button(t("Load live data for this district", lang) + " (NASA POWER)", key="w_load"):
        try:
            st.session_state.water_weather = predict.latest_weeks(district)
            w = st.session_state.water_weather
            st.success(f"{t('Live data loaded', lang)}: {w['from']} → {w['to']}")
        except Exception as error:  # e.g. no internet
            st.error(f"{t('Could not load live data', lang)}: {error}")

    w = st.session_state.water_weather
    c1, c2, c3, c4 = st.columns(4)
    tmax = c1.number_input(t("Max temperature (°C)", lang), 0.0, 50.0, float(w["tmax"]))
    tmin = c2.number_input(t("Min temperature (°C)", lang), -5.0, 40.0, float(w["tmin"]))
    humidity = c3.number_input(t("Humidity (%)", lang), 0.0, 100.0, float(w["humidity"]))
    wind = c4.number_input(t("Wind (m/s)", lang), 0.0, 20.0, float(w["wind"]))
    c1, c2, c3, c4 = st.columns(4)
    radiation = c1.number_input(t("Sunshine energy (MJ/m²/day)", lang), 0.0, 35.0, float(w["radiation"]))
    rain = c2.number_input(t("Rain this week (mm)", lang), 0.0, 500.0, float(w["rain_mm"]))
    rain_prev = c3.number_input(t("Rain last week (mm)", lang), 0.0, 500.0, float(w["rain_prev_week"]))
    dry_days = c4.number_input(t("Dry days this week", lang), 0, 7, int(w["dry_days"]))

    if st.button(t("Predict", lang), type="primary", key="w_predict"):
        label, confidence, probs, numbers = predict.irrigation_need(
            crop, stage, district, tmax, tmin, humidity, wind, radiation, rain, rain_prev, dry_days)
        st.subheader(f"{t('Irrigation need', lang)}: :{COLOUR[label]}[{t(label, lang)}]")
        st.write(f"{t('Model confidence', lang)}: **{confidence:.0%}**")
        st.write(f"{t('Estimated crop water need this week', lang)}: **{numbers['etc_mm']} mm** "
                 f"(ET0 {numbers['et0_mm']} mm × Kc {predict.kc_for(crop, stage):.2f}); "
                 f"rain does not cover about **{numbers['net_need_mm']} mm**.")
        st.caption(t("Probability of each class", lang))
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
