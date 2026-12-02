"""
Step 6: Streamlit app for CLIMATE RESILIENCE with 2 tabs.
  Tab 1 "Climate Stress Predictor": crop + month + rain/heat/dry-spell numbers (typed in, or the
        latest 30 days of real NASA POWER weather for a district, compared with the 1991-2020 normal)
        -> Low/Medium/High, confidence, resilient practices from our notes
  Tab 2 "Ask AgriBot": the shared chatbot (answers only from our notes, with citations)

Run (from the repo root): streamlit run climate/app.py
"""
import calendar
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


def tip_query(crop, rain_dev, dry_spell, heat_days, normal_rain):
    """Pick resilient practices that match the main stress."""
    if heat_days >= 5:
        return f"heat stress {crop} high temperature"
    if normal_rain >= 50 and (rain_dev <= -20 or dry_spell >= 14):
        return "dry spell drought mulching protective irrigation short-duration varieties"
    if normal_rain >= 50 and rain_dev >= 60:
        return "excess rain waterlogging drainage"
    return "climate resilient practices crop insurance weather advisory"


def predictor_tab(lang):
    """The climate-stress predictor (also used by the integrated app)."""
    c1, c2 = st.columns(2)
    crop = c1.selectbox(t("Crop", lang), list(predict.CROPS), format_func=lambda v: pretty(v, lang), key="c_crop")
    district = c2.selectbox(t("District", lang), list(predict.DISTRICTS), format_func=lambda v: t(v, lang), key="c_district")

    if "climate_inputs" not in st.session_state:   # a normal July in Mandya to start with
        st.session_state.climate_inputs = {"month": 7, "rain_mm": 90.0, "rainy_days": 9, "max_dry_spell": 6,
                                           "tmax_mean": 28.0, "heat_days": 0, **predict.normals("Mandya", 7)}
    if st.button(t("Load live data for this district", lang) + " (NASA POWER, last 30 days)", key="c_load"):
        try:
            st.session_state.climate_inputs = predict.latest_month(district, crop)
            st.success(f"{t('Live data loaded', lang)}: {st.session_state.climate_inputs['from']} → "
                       f"{st.session_state.climate_inputs['to']}")
        except Exception as error:  # e.g. no internet
            st.error(f"{t('Could not load live data', lang)}: {error}")

    v = st.session_state.climate_inputs
    c1, c2, c3, c4 = st.columns(4)
    month = c1.selectbox(t("Month", lang), range(1, 13), index=int(v["month"]) - 1,
                         format_func=lambda m: calendar.month_name[m], key="c_month")
    normal = predict.normals(district, month)
    rain = c2.number_input(t("Rain this month (mm)", lang), 0.0, 2000.0, float(v["rain_mm"]))
    rainy_days = c3.number_input(t("Rainy days", lang), 0, 31, int(v["rainy_days"]))
    dry_spell = c4.number_input(t("Longest dry spell (days)", lang), 0, 31, int(v["max_dry_spell"]))
    c1, c2, c3, c4 = st.columns(4)
    tmax = c1.number_input(t("Mean max temperature (°C)", lang), 15.0, 48.0, float(v["tmax_mean"]))
    heat_days = c2.number_input(t("Hot days above the crop's limit", lang) + f" (≥{predict.CROPS[crop]['heat_c']} °C)",
                                0, 31, int(v["heat_days"]))
    c3.metric(t("Normal rain (mm)", lang), normal["normal_rain_mm"])
    c4.metric(t("Normal max temperature (°C)", lang), normal["normal_tmax"])
    if month not in predict.CROPS[crop]["months"]:
        st.info("This crop is not usually in the field in this month in Karnataka, so the result is less reliable.")

    if st.button(t("Predict", lang), type="primary", key="c_predict"):
        label, confidence, probs, rain_dev = predict.climate_stress(
            crop, month, rain, normal["normal_rain_mm"], rainy_days, dry_spell, tmax, normal["normal_tmax"], heat_days)
        st.subheader(f"{t('Climate stress', lang)}: :{COLOUR[label]}[{t(label, lang)}]")
        st.write(f"{t('Model confidence', lang)}: **{confidence:.0%}** · rain {rain_dev:+d}% vs the 1991-2020 normal")
        st.caption(t("Probability of each class", lang))
        st.bar_chart(pd.Series(probs).reindex(["Low", "Medium", "High"]))
        show_tips(tip_query(crop, rain_dev, dry_spell, heat_days, normal["normal_rain_mm"]), lang)


def main():
    st.set_page_config(page_title="AgriBot - Climate Resilience", page_icon="🌦️")
    lang = "English"   # the app is English only
    st.title("🌦️ " + t("Farmer AgriBot", lang) + " - " + t("Climate Resilience", lang))
    show_disclaimer(lang)
    tab1, tab2 = st.tabs([t("Climate Stress Predictor", lang), t("Ask AgriBot", lang)])
    with tab1:
        predictor_tab(lang)
    with tab2:
        chat_tab(lang)


if __name__ == "__main__":   # Streamlit runs this file as __main__
    main()
