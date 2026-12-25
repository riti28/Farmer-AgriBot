"""
Step 6: Streamlit app for crop recommendations, climate stress and Ask AgriBot.
  The "Weather check" recommends crops for a month's weather, and rates the climate stress of one crop: crop + the daily weather of a month (the latest 30 days from
        NASA POWER, or a past month), compared with the 1991-2020 normal -> CNN -> Low/Medium/High,
        confidence, resilient practices from our notes
  "Ask a question": the shared chatbot (answers only from our notes, with citations)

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
from chatbot import farm_ui as ui
from chatbot.chat_ui import chat_tab, show_tips
from chatbot.modules import fresh_import

# this folder's code; imported again automatically after a git push changes it
recommend = fresh_import(HERE, ["fetch_data", "make_dataset", "recommend"])
predict = fresh_import(HERE, ["predict"])

BEST_CROPS, ONE_CROP = "Which crop suits the weather?", "Is the weather hard on my crop?"
LATEST, PAST = "The last 30 days", "An older month (1991 to 2024)"
ADVICE = {
    "Low": "The weather was close to what this crop needs.",
    "Medium": "Rain or heat was not ideal for this crop. Look at your plants for signs of stress.",
    "High": "Rain or heat was far from what this crop needs. Check your field and act on the tips below.",
}


def tip_query(crop, rain_dev, dry_spell, heat_days, normal_rain):
    """Pick resilient practices that match the main stress."""
    if heat_days >= 5:
        return f"heat stress {crop} high temperature"
    if normal_rain >= 50 and (rain_dev <= -20 or dry_spell >= 14):
        return "dry spell drought mulching protective irrigation short-duration varieties"
    if normal_rain >= 50 and rain_dev >= 60:
        return "excess rain waterlogging drainage"
    return "climate resilient practices crop insurance weather advisory"


@st.cache_data(ttl=3 * 3600, show_spinner=False)
def latest_days(district):
    """The latest 30 days of weather, kept for 3 hours."""
    return predict.latest_days(district)


def rain_words(s):
    """'40% less rain than normal' from the summary numbers."""
    change = s["rain_dev_pct"]
    size = "about the normal rain" if abs(change) < 5 else f"{abs(change)}% {'more' if change > 0 else 'less'} rain than normal"
    return size[0].upper() + size[1:]


def stress_tab(lang="English"):
    """The climate-stress check (also used by the main app).
    The CNN reads the daily rain and max temperature of a month: the latest 30 days or a past month."""
    ui.step(2, "Which crop do you grow?")
    crop = ui.picture_choice("Crop", predict.CROPS, ui.CROP_NAMES, key="c_crop")
    ui.step(3, "Where is your field?")
    district = st.selectbox("District in Karnataka", list(predict.DISTRICTS), key="c_district")
    ui.step(4, "Which weather should we use?")
    source = st.radio("Weather", [LATEST, PAST], horizontal=True, key="c_source", label_visibility="collapsed", width="stretch")
    if source == PAST:
        c1, c2 = st.columns(2)
        month = c1.selectbox("Month", range(1, 13), index=6, format_func=lambda m: calendar.month_name[m], key="c_month")
        year = c2.selectbox("Year", list(range(2024, 1990, -1)), key="c_year")

    if st.button("Check the weather", type="primary", key="c_predict", width="stretch"):
        if source == PAST:
            days = predict.past_month(district, year, month)
        else:
            try:
                with st.spinner(f"Getting the weather for {district}..."):
                    days = latest_days(district)
            except Exception:  # e.g. no internet
                st.error("We could not get the weather. Check your internet and try again, "
                         f"or choose “{PAST}” in step 4.")
                return
            month = int(pd.Timestamp(days["date"].iloc[-1]).month)    # compared with this month's normal
        heat = predict.CROPS[crop]["heat_c"]
        label, confidence, probs, s = predict.climate_stress(crop, district, month, days["PRECTOTCORR"], days["T2M_MAX"])
        ui.signal(label.lower(), f"Weather stress for {ui.CROP_NAMES[crop].lower()} in {district}", label, ADVICE[label])
        start, end = pd.Timestamp(days["date"].iloc[0]), pd.Timestamp(days["date"].iloc[-1])
        st.caption(f"Weather from {start:%d %b} to {end:%d %b %Y}, compared with a normal {calendar.month_name[month]}")
        if month not in predict.CROPS[crop]["months"]:
            st.info("This crop is not usually in the field in this month in Karnataka, so the result is less reliable.")
        ui.farm_list([
            (None, rain_words(s), f"{s['rain_mm']:.0f} mm fell. A normal month has {s['normal_rain_mm']:.0f} mm.", None, ""),
            (None, f"Longest time without rain: {s['max_dry_spell']} days", "Days in a row with less than 2.5 mm", None, ""),
            (None, f"Very hot days: {s['heat_days']}", f"Days that reached {heat} °C, too hot for this crop", None, ""),
            (None, f"Rainy days: {s['rainy_days']}", "Days with at least 2.5 mm of rain", None, ""),
        ])
        show_tips(tip_query(crop, s["rain_dev_pct"], s["max_dry_spell"], s["heat_days"], s["normal_rain_mm"]))
        with st.expander("More details"):
            st.write(f"Model confidence (CNN neural network): **{confidence:.0%}**")
            st.bar_chart(pd.Series(probs).reindex(["Low", "Medium", "High"]))
            st.caption("Rain each day")
            st.bar_chart(days.set_index("date")[["PRECTOTCORR"]].rename(columns={"PRECTOTCORR": "rain (mm/day)"}))
            st.caption("Hottest temperature each day, and the crop's limit")
            st.line_chart(days.set_index("date")[["T2M_MAX"]].assign(limit=heat)
                          .rename(columns={"T2M_MAX": "max temperature (°C)", "limit": f"{crop} heat limit"}))


def recommendation_tab(lang="English"):
    ui.step(2, "Where and when will you grow?")
    c1, c2 = st.columns(2)
    district = c1.selectbox("District in Karnataka", list(predict.DISTRICTS), key="crop_weather_district")
    month = c2.selectbox("Month", range(1, 13), index=6, format_func=lambda m: calendar.month_name[m],
                         key="crop_weather_month")
    typical = recommend.typical_weather(district, month)
    location_key = f"{district}_{month}"
    max_days = calendar.monthrange(2024, month)[1]

    with st.form("crop_weather_form", border=False):
        with st.expander("Change the weather (if you expect a different month)"):
            st.caption(f"These boxes start with the usual weather for {district} in {calendar.month_name[month]}.")
            c1, c2 = st.columns(2)
            mean_temp = c1.number_input("Average temperature (°C)", value=round(float(typical.mean_temp_c), 1),
                                        step=0.5, key=f"crop_mean_{location_key}")
            mean_high = c2.number_input("Usual daytime high (°C)", value=round(float(typical.tmax_mean), 1),
                                        step=0.5, key=f"crop_high_{location_key}")
            humidity = c1.number_input("Humidity (%)", 0.0, 100.0,
                                       value=round(float(typical.humidity_pct), 1), step=1.0,
                                       key=f"crop_humidity_{location_key}")
            rain = c2.number_input("Rain in the month (mm)", min_value=0.0,
                                   value=round(float(typical.rain_mm), 1), step=1.0,
                                   key=f"crop_rain_{location_key}")
            st.caption("You can leave these boxes empty.")
            c1, c2 = st.columns(2)
            rainy = c1.number_input("Rainy days (at least 2.5 mm)", 0, max_days, value=None, key="crop_rainy_days")
            dry = c2.number_input("Longest time without rain (days)", 0, max_days, value=None, key="crop_dry_spell")
            hot_days = c1.number_input("Very hot days in a row", 0, max_days, value=0, key="crop_hot_days")
            hot_high = c2.number_input("Highest temperature on those days (°C)", value=None, step=0.5, key="crop_hot_high")
        submitted = st.form_submit_button("Show the best crops", type="primary", width="stretch")

    if submitted:
        try:
            ranked = recommend.rank_crops(district, month, mean_temp_c=mean_temp, mean_high_c=mean_high,
                                         humidity_pct=humidity, rain_mm=rain, rainy_days=rainy, dry_spell=dry,
                                         hot_days=hot_days, hot_high_c=hot_high)
        except ValueError as error:
            st.error(str(error))
            return
        best_score = ranked["Mean stress points"].min()
        best = ranked["Mean stress points"] == best_score
        names = ranked["Crop"].map(ui.CROP_NAMES)
        stressed = ranked["Low-stress scenarios"].max() == 0   # no crop does well in this weather
        if len(ranked) == 1:
            st.subheader(f"{names[0]} is the only one of our crops usually growing in {calendar.month_name[month]}")
        elif best.all():
            st.subheader(f"All {len(ranked)} crops " + ("face the same weather stress" if stressed
                                                        else "suit this weather equally"))
        else:
            st.subheader(f"{'Least stress' if stressed else 'Best'} in this weather: {', '.join(names[best])}")
        if stressed:
            st.warning("Every crop has some estimated stress under these conditions.")
        ui.farm_list([(row.Crop, ui.CROP_NAMES[row.Crop],
                       f"Little weather stress in {low:.0%} of similar past months", "low" if is_best and not stressed else "medium",
                       "More stress" if not is_best else "Some stress" if stressed else "Best fit")
                      for row, low, is_best in zip(ranked.itertuples(), ranked["Low-stress scenarios"], best)])
        with st.expander("More details"):
            st.dataframe(ranked.assign(Crop=names), hide_index=True, width="stretch", column_config={
                "Low-stress scenarios": st.column_config.NumberColumn(format="percent"),
            })
            st.caption("Lower stress points indicate a better climate fit. Humidity helps match historical weather. "
                       "Scores estimate weather stress using the project's rules and seasonal crop calendar.")


def predictor_tab(lang="English"):
    """Weather tools shared with the main AgriBot app."""
    ui.step(1, "What do you want to know?")
    mode = st.radio("Weather check", [BEST_CROPS, ONE_CROP], horizontal=True, key="climate_tool",
                    label_visibility="collapsed", width="stretch")
    if mode == BEST_CROPS:
        recommendation_tab()
    else:
        stress_tab()


def main():
    st.set_page_config(page_title="Weather Check - AgriBot", page_icon="🌦️")
    ui.style("weather")
    ui.header("weather", "Weather Check", "Find crops that suit the rain and heat in your district")
    tab1, tab2 = st.tabs(["Check the weather", "Ask a question"])
    with tab1:
        predictor_tab()
    with tab2:
        chat_tab()
    ui.note()


if __name__ == "__main__":   # Streamlit runs this file as __main__
    main()
