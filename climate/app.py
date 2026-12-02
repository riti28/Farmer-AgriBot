"""
Step 6: Streamlit app for CLIMATE RESILIENCE with 2 tabs.
  Tab 1 "Climate Stress Predictor": crop + the daily weather of a month (the latest 30 days from
        NASA POWER, or a past month), compared with the 1991-2020 normal -> CNN -> Low/Medium/High,
        confidence, resilient practices from our notes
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
from chatbot.modules import fresh_import

# this folder's code; imported again automatically after a git push changes it
predict = fresh_import(HERE, ["fetch_data", "make_dataset", "predict"])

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
    """The climate-stress predictor (also used by the integrated app).
    The CNN reads the daily rain and max temperature of a month: the latest 30 days or a past month."""
    c1, c2 = st.columns(2)
    crop = c1.selectbox("Crop", list(predict.CROPS), format_func=lambda v: pretty(v, lang), key="c_crop")
    district = c2.selectbox("District", list(predict.DISTRICTS), key="c_district")

    source = st.radio("Weather", ["Latest 30 days (NASA POWER, live)", "A past month (1991-2024 data)"],
                      horizontal=True, key="c_source")
    if source.startswith("A past"):
        c1, c2 = st.columns(2)
        year = c1.selectbox("Year", list(range(2024, 1990, -1)), key="c_year")
        month = c2.selectbox("Month", range(1, 13), index=6, format_func=lambda m: calendar.month_name[m], key="c_month")
        days = predict.past_month(district, year, month)
    else:
        if st.button("Load the latest 30 days for this district", key="c_load"):
            try:
                st.session_state.climate_days = (district, predict.latest_days(district))
            except Exception as error:  # e.g. no internet
                st.error(f"Could not load live data: {error}")
        saved = st.session_state.get("climate_days")
        days = saved[1] if saved and saved[0] == district else None
        if days is None:
            st.info("Click the button to load the latest weather.")
            return
        month = int(pd.Timestamp(days["date"].iloc[-1]).month)    # compared with this month's normal

    heat = predict.CROPS[crop]["heat_c"]
    st.caption(f"Weather from {pd.Timestamp(days['date'].iloc[0]).date()} to {pd.Timestamp(days['date'].iloc[-1]).date()}, "
               f"compared with the 1991-2020 normal for {calendar.month_name[month]}")
    st.bar_chart(days.set_index("date")[["PRECTOTCORR"]].rename(columns={"PRECTOTCORR": "rain (mm/day)"}))
    st.line_chart(days.set_index("date")[["T2M_MAX"]].assign(limit=heat)
                  .rename(columns={"T2M_MAX": "max temperature (°C)", "limit": f"{crop} heat limit"}))
    if month not in predict.CROPS[crop]["months"]:
        st.info("This crop is not usually in the field in this month in Karnataka, so the result is less reliable.")

    if st.button("Predict", type="primary", key="c_predict"):
        label, confidence, probs, s = predict.climate_stress(crop, district, month, days["PRECTOTCORR"], days["T2M_MAX"])
        st.subheader(f"Climate stress: :{COLOUR[label]}[{label}]")
        st.write(f"Model confidence (CNN neural network): **{confidence:.0%}**")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Rain vs normal", f"{s['rain_dev_pct']:+d}%", f"{s['rain_mm']} mm (normal {s['normal_rain_mm']})",
                  delta_color="off")
        c2.metric("Longest dry spell", f"{s['max_dry_spell']} days")
        c3.metric(f"Hot days (≥{heat} °C)", s["heat_days"])
        c4.metric("Rainy days", s["rainy_days"])
        st.caption("Probability of each class")
        st.bar_chart(pd.Series(probs).reindex(["Low", "Medium", "High"]))
        show_tips(tip_query(crop, s["rain_dev_pct"], s["max_dry_spell"], s["heat_days"], s["normal_rain_mm"]), lang)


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
