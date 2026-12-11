"""
Step 6: Streamlit app for crop recommendations, climate stress and Ask AgriBot.
  Climate tools include manual crop recommendations and the "Climate Stress Predictor": crop + the daily weather of a month (the latest 30 days from
        NASA POWER, or a past month), compared with the 1991-2020 normal -> CNN -> Low/Medium/High,
        confidence, resilient practices from our notes
  "Ask AgriBot": the shared chatbot (answers only from our notes, with citations)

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
recommend = fresh_import(HERE, ["fetch_data", "make_dataset", "recommend"])
predict = fresh_import(HERE, ["predict"])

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


def stress_tab(lang):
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



def recommendation_tab(lang):
    c1, c2 = st.columns(2)
    district = c1.selectbox("District", list(predict.DISTRICTS), key="crop_weather_district")
    month = c2.selectbox("Month", range(1, 13), index=6, format_func=lambda m: calendar.month_name[m],
                         key="crop_weather_month")
    typical = recommend.typical_weather(district, month)
    location_key = f"{district}_{month}"
    st.caption("Starts with typical weather for the selected district and month. Edit the values to test a scenario.")
    max_days = calendar.monthrange(2024, month)[1]

    with st.form("crop_weather_form"):
        c1, c2 = st.columns(2)
        mean_temp = c1.number_input("Average temperature (°C)", value=round(float(typical.mean_temp_c), 1),
                                    step=0.5, key=f"crop_mean_{location_key}")
        mean_high = c2.number_input("Average daily high (°C)", value=round(float(typical.tmax_mean), 1),
                                    step=0.5, key=f"crop_high_{location_key}")
        humidity = c1.number_input("Average relative humidity (%)", 0.0, 100.0,
                                   value=round(float(typical.humidity_pct), 1), step=1.0,
                                   key=f"crop_humidity_{location_key}")
        rain = c2.number_input("Total monthly rainfall (mm)", min_value=0.0,
                               value=round(float(typical.rain_mm), 1), step=1.0,
                               key=f"crop_rain_{location_key}")
        with st.expander("Rainfall pattern and short hot spell (optional)"):
            c1, c2 = st.columns(2)
            rainy = c1.number_input("Rainy days (at least 2.5 mm)", 0, max_days, value=None, key="crop_rainy_days")
            dry = c2.number_input("Longest dry spell (days)", 0, max_days, value=None, key="crop_dry_spell")
            hot_days = c1.number_input("Hot spell duration (days)", 0, max_days, value=0, key="crop_hot_days")
            hot_high = c2.number_input("Hot spell daily high (°C)", value=None, step=0.5, key="crop_hot_high")
            st.caption("For a sudden spike, enter the expected high and how many days it will last.")
        submitted = st.form_submit_button("Recommend crops", type="primary")

    if submitted:
        try:
            ranked = recommend.rank_crops(district, month, mean_temp_c=mean_temp, mean_high_c=mean_high,
                                         humidity_pct=humidity, rain_mm=rain, rainy_days=rainy, dry_spell=dry,
                                         hot_days=hot_days, hot_high_c=hot_high)
        except ValueError as error:
            st.error(str(error))
            return
        best_score = ranked["Mean stress points"].min()
        ranked["Crop"] = ranked["Crop"].map(lambda crop: pretty(crop, lang))
        best = ranked.loc[ranked["Mean stress points"] == best_score, "Crop"]
        title = "Lowest estimated climate stress" if len(best) == 1 else "Tied for lowest estimated climate stress"
        st.subheader(f"{title}: {', '.join(best)}")
        if ranked["Low-stress scenarios"].max() == 0:
            st.warning("Every crop has some estimated stress under these conditions.")
        st.dataframe(ranked, hide_index=True, width="stretch", column_config={
            "Low-stress scenarios": st.column_config.NumberColumn(format="percent"),
        })
        st.caption("Lower stress points indicate a better climate fit. Humidity helps match historical weather. "
                   "Scores estimate weather stress using the project's rules and seasonal crop calendar.")


def predictor_tab(lang):
    """Climate tools shared with the combined AgriBot app."""
    mode = st.radio("Climate tool", ["Recommend crops", "Check a crop for climate stress"],
                    horizontal=True, key="climate_tool")
    if mode == "Recommend crops":
        recommendation_tab(lang)
    else:
        stress_tab(lang)


def main():
    st.set_page_config(page_title="AgriBot - Climate Resilience", page_icon="🌦️")
    lang = "English"   # the app is English only
    st.title("🌦️ " + t("Farmer AgriBot", lang) + " - " + t("Climate Resilience", lang))
    show_disclaimer(lang)
    tab1, tab2 = st.tabs(["Climate tools", t("Ask AgriBot", lang)])
    with tab1:
        predictor_tab(lang)
    with tab2:
        chat_tab(lang)


if __name__ == "__main__":   # Streamlit runs this file as __main__
    main()
