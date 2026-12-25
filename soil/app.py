"""
Step 6: Streamlit app for SOIL HEALTH with 2 tabs.
  Tab 1 "Soil check": crop + soil + yearly weather (real SoilGrids soil and the last 12 months of
        NASA POWER weather for a district, or typed in from a soil test) -> Suitable / Moderately suitable /
        Not suitable as a traffic light, all 5 crops compared, tips from our notes, confidence
  Tab 2 "Ask a question": the shared chatbot (answers only from our notes, with citations)

Run (from the repo root): streamlit run soil/app.py
"""
import os
import sys
from datetime import date, timedelta
import pandas as pd
import streamlit as st

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))   # repo root, so "chatbot" can be imported
sys.path.insert(0, HERE)                    # this folder, so "predict" can be imported
from chatbot import farm_ui as ui
from chatbot.chat_ui import chat_tab, show_tips
from chatbot.modules import fresh_import

# this folder's code; imported again automatically after a git push changes it
predict = fresh_import(HERE, ["fetch_data", "make_dataset", "predict"])

ORDER = ["Suitable", "Moderately suitable", "Not suitable"]
SIGNAL = {"Suitable": "low", "Moderately suitable": "medium", "Not suitable": "high"}   # traffic-light colour
MATCH = {"Suitable": "Good match", "Moderately suitable": "Fair match", "Not suitable": "Poor match"}
ADVICE = {
    "Suitable": "Your soil and rain suit this crop.",
    "Moderately suitable": "With rain alone it can grow here, but the soil or rain is not ideal.",
    "Not suitable": "With rain alone, this crop does not suit your field. With irrigation it may still grow.",
}
AUTOMATIC, TYPED = "Use the soil of my district", "I have a soil test report"


def tip_query(crop, ph):
    if ph < 5.5:
        return "acid soils liming"
    if ph > 8.5:
        return "sodic soil gypsum saline"
    return f"soil test fertilizer organic matter {crop}"


@st.cache_data(ttl=6 * 3600, show_spinner=False)
def district_inputs(district):
    """Saved SoilGrids soil of the district + its last 12 months of weather (quick: no live soil lookup)."""
    lat, lon = predict.DISTRICTS[district]
    today = date.today()
    daily = predict.fetch_daily(lat, lon, (today - timedelta(days=380)).strftime("%Y%m%d"),
                                today.strftime("%Y%m%d")).dropna().tail(365)
    return {**predict.saved_soil(district), "rain_mm": round(float(daily["rain"].sum()), 1),
            "temp_c": round(float(daily["temp"].mean()), 1)}


def soil_report_form(district):
    """Boxes for the numbers of a soil test, filled in with the district's values to start from."""
    if "soil_inputs" not in st.session_state or st.session_state.get("soil_district") != district:
        st.session_state.soil_inputs = {**predict.saved_soil(district), "rain_mm": 800.0, "temp_c": 25.0}
        st.session_state.soil_district = district
    st.caption("Type the numbers from your Soil Health Card or soil test. "
               "Leave a box as it is if you do not have that number.")
    if st.button("Fill in from the live soil map (about 30 seconds)", key="s_load"):
        with st.spinner("Getting the soil and weather for your district..."):
            try:
                st.session_state.soil_inputs = predict.live_inputs(district)
                v = st.session_state.soil_inputs
                st.success(f"Filled in. Soil: {v['soil_source']}. Weather: {v['from']} to {v['to']}.")
            except Exception:  # e.g. no internet
                st.error("We could not get the soil and weather. Check your internet and try again, or type the numbers.")
    v = st.session_state.soil_inputs
    c1, c2 = st.columns(2)
    values = {
        "phh2o": c1.number_input("Soil pH", 3.0, 10.0, float(v["phh2o"]), step=0.1,
                                 help="7 is neutral. Below 5.5 is sour (acid) soil, above 8.5 is alkaline soil."),
        "soc": c2.number_input("Organic carbon (g/kg)", 0.0, 100.0, float(v["soc"]),
                               help="If your card shows percent, multiply it by 10."),
        "nitrogen": c1.number_input("Nitrogen (g/kg)", 0.01, 10.0, float(v["nitrogen"]),
                                    help="Total nitrogen in the soil."),
        "cec": c2.number_input("CEC (cmol/kg)", 0.0, 100.0, float(v["cec"]),
                               help="How well the soil holds plant food. Clay soils have a higher number."),
    }
    c1, c2, c3 = st.columns(3)
    values["sand"] = c1.number_input("Sand (%)", 0.0, 100.0, float(v["sand"]))
    values["silt"] = c2.number_input("Silt (%)", 0.0, 100.0, float(v["silt"]))
    values["clay"] = c3.number_input("Clay (%)", 0.0, 100.0, float(v["clay"]))
    c1, c2 = st.columns(2)
    values["rain_mm"] = c1.number_input("Rain in the last 12 months (mm)", 0.0, 6000.0, float(v["rain_mm"]))
    values["temp_c"] = c2.number_input("Average temperature (°C)", 0.0, 45.0, float(v["temp_c"]))
    return values


def predictor_tab(lang="English"):
    """The crop-suitability check (also used by the main app)."""
    ui.step(1, "Which crop do you want to grow?")
    crop = ui.picture_choice("Crop", predict.ECOCROP, ui.CROP_NAMES, key="s_crop")
    ui.step(2, "Where is your field?")
    district = st.selectbox("District in Karnataka", list(predict.DISTRICTS), key="s_district")
    ui.step(3, "What do you know about your soil?")
    source = st.radio("Soil", [AUTOMATIC, TYPED], key="s_source", horizontal=True, label_visibility="collapsed", width="stretch")
    values = soil_report_form(district) if source == TYPED else None

    if st.button("Check my soil", type="primary", key="s_predict", width="stretch"):
        if values is None:
            try:
                with st.spinner(f"Getting the soil and weather for {district}..."):
                    values = district_inputs(district)
            except Exception:  # e.g. no internet
                st.error("We could not get the weather. Check your internet and try again, "
                         f"or choose “{TYPED}” in step 3.")
                return
        label, confidence, probs = predict.suitability(crop, **values)
        ui.signal(SIGNAL[label], f"{ui.CROP_NAMES[crop]} in {district}", MATCH[label], ADVICE[label])
        st.subheader("How the crops compare")
        st.caption("With rain alone. Irrigation is not counted.")
        compare = predict.all_crops(values)
        ranked = sorted(compare.items(), key=lambda item: (ORDER.index(item[1][0]), -item[1][1]))
        ui.farm_list([(c, ui.CROP_NAMES[c], "Your choice" if c == crop else "", SIGNAL[lab], MATCH[lab])
                      for c, (lab, _) in ranked])
        show_tips(tip_query(crop, values["phh2o"]))
        with st.expander("More details"):
            st.write(f"Result: **{label}**. Model confidence (Transformer neural network): **{confidence:.0%}**")
            st.bar_chart(pd.Series(probs).reindex(ORDER))
            st.dataframe(pd.DataFrame([{"Crop": ui.CROP_NAMES[c], "Crop suitability": lab, "Model confidence": f"{conf:.0%}"}
                                       for c, (lab, conf) in compare.items()]), hide_index=True)
            st.write(f"Numbers used: soil pH {values['phh2o']:.1f}, organic carbon {values['soc']:.1f} g/kg, "
                     f"nitrogen {values['nitrogen']:.2f} g/kg, CEC {values['cec']:.1f} cmol/kg, "
                     f"sand {values['sand']:.0f}%, silt {values['silt']:.0f}%, clay {values['clay']:.0f}%, "
                     f"rain {values['rain_mm']:.0f} mm a year, average {values['temp_c']:.1f} °C.")


def main():
    st.set_page_config(page_title="Soil Check - AgriBot", page_icon="🌱")
    ui.style("soil")
    ui.header("soil", "Soil Check", "Which crop suits your soil and rain?")
    tab1, tab2 = st.tabs(["Check my soil", "Ask a question"])
    with tab1:
        predictor_tab()
    with tab2:
        chat_tab()
    ui.note()


if __name__ == "__main__":   # Streamlit runs this file as __main__
    main()
