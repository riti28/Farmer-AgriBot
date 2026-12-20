"""
Step 6: Streamlit app for WATER CONSERVATION with 2 tabs.
  Tab 1 "Irrigation Need Predictor": crop + stage + 14 days of daily weather (the latest real days
        from NASA POWER, or a past week) -> LSTM -> Low/Medium/High, recommendation
  Tab 2 "Ask AgriBot": the shared chatbot (answers only from our notes, with citations)

Run (from the repo root): streamlit run water/app.py
"""
from html import escape
import os
import sys
import pandas as pd
import streamlit as st

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))   # repo root, so "chatbot" can be imported
sys.path.insert(0, HERE)                    # this folder, so "predict" can be imported
from chatbot.chat_ui import chat_tab, show_disclaimer
from chatbot.kannada import pretty, t
from chatbot.modules import fresh_import

# this folder's code; imported again automatically after a git push changes it
predict = fresh_import(HERE, ["fetch_data", "make_dataset", "predict"])

def prediction_card(crop, district, label):
    advice = {
        "Low": "Check soil moisture before watering. If the root zone is still moist, wait and check again.",
        "Medium": "Plan irrigation according to the crop's current soil moisture and field conditions.",
        "High": "Check the root zone promptly. If the soil is dry, prioritise irrigation.",
    }
    st.markdown(f"""
<div style="background:#000;color:#e7e7e7;border:1px solid #272727;border-radius:15px;padding:15px;font-size:20px;line-height:1.6">
<div style="font-size:23px;font-weight:700;margin-bottom:15px">Water Conservation – Prediction</div>
<b>Selected crop</b><br>{escape(crop)}
<div style="margin-top:15px"><b>District</b><br>{escape(district)}</div>
<div style="border-top:1px solid #181818;margin:24px 0;padding-top:24px">
<b style="font-size:18px;color:#ccc">Predicted irrigation requirement</b>
<div style="font-size:30px;font-weight:600;color:#00c45b;margin:11px 0">{escape(label)}</div>
<span style="background:#001e0e;color:#00cb60;font-size:15px;font-weight:600;padding:4px 9px;border-radius:16px">LSTM prediction</span>
</div>
<b>Recommendation</b>
<div style="margin-top:16px">Irrigation demand is estimated to be at a {label.lower()} level. {advice[label]}</div>
</div>
""", unsafe_allow_html=True)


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
        label, *_ = predict.irrigation_need(crop, stage, days)
        prediction_card(pretty(crop, lang), district, label)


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
