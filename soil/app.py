"""
Step 6: Streamlit app for SOIL HEALTH with 2 tabs.
  Tab 1 "Crop Suitability Predictor": crop + soil + yearly weather (typed in, or real SoilGrids soil
        and the last 12 months of NASA POWER weather for a district) -> Suitable / Moderately suitable /
        Not suitable, confidence, all 5 crops compared, tips from our notes
  Tab 2 "Ask AgriBot": the shared chatbot (answers only from our notes, with citations)

Run (from the repo root): streamlit run soil/app.py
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

COLOUR = {"Suitable": "green", "Moderately suitable": "orange", "Not suitable": "red"}
ORDER = ["Suitable", "Moderately suitable", "Not suitable"]


def tip_query(crop, ph):
    if ph < 5.5:
        return "acid soils liming"
    if ph > 8.5:
        return "sodic soil gypsum saline"
    return f"soil test fertilizer organic matter {crop}"


def predictor_tab(lang):
    """The crop-suitability predictor (also used by the integrated app)."""
    c1, c2 = st.columns(2)
    crop = c1.selectbox(t("Crop", lang), list(predict.ECOCROP), format_func=lambda v: pretty(v, lang), key="s_crop")
    district = c2.selectbox(t("District", lang), list(predict.DISTRICTS), format_func=lambda v: t(v, lang), key="s_district")

    if "soil_inputs" not in st.session_state or st.session_state.get("soil_district") != district:
        weather = {"rain_mm": 800.0, "temp_c": 25.0}   # until live data is loaded
        st.session_state.soil_inputs = {**predict.saved_soil(district), **weather}
        st.session_state.soil_district = district
    if st.button(t("Load live data for this district", lang) + " (SoilGrids + NASA POWER)", key="s_load"):
        with st.spinner("SoilGrids can take ~30 s..."):
            try:
                st.session_state.soil_inputs = predict.live_inputs(district)
                v = st.session_state.soil_inputs
                st.success(f"{t('Live data loaded', lang)}: soil = {v['soil_source']}; weather {v['from']} → {v['to']}")
            except Exception as error:  # e.g. no internet
                st.error(f"{t('Could not load live data', lang)}: {error}")

    v = st.session_state.soil_inputs
    st.markdown(f"**{t('Soil', lang)}** (0-30 cm)")
    c1, c2, c3, c4 = st.columns(4)
    ph = c1.number_input(t("Soil pH", lang), 3.0, 10.0, float(v["phh2o"]), step=0.1)
    soc = c2.number_input(t("Organic carbon (g/kg)", lang), 0.0, 100.0, float(v["soc"]))
    nitrogen = c3.number_input(t("Nitrogen (g/kg)", lang), 0.01, 10.0, float(v["nitrogen"]))
    cec = c4.number_input(t("CEC (cmol/kg)", lang), 0.0, 100.0, float(v["cec"]))
    c1, c2, c3 = st.columns(3)
    sand = c1.number_input(t("Sand (%)", lang), 0.0, 100.0, float(v["sand"]))
    silt = c2.number_input(t("Silt (%)", lang), 0.0, 100.0, float(v["silt"]))
    clay = c3.number_input(t("Clay (%)", lang), 0.0, 100.0, float(v["clay"]))
    st.markdown(f"**{t('Weather', lang)}**")
    c1, c2 = st.columns(2)
    rain = c1.number_input(t("Rain in the last 12 months (mm)", lang), 0.0, 6000.0, float(v["rain_mm"]))
    temp = c2.number_input(t("Mean temperature (°C)", lang), 0.0, 45.0, float(v["temp_c"]))

    if st.button(t("Predict", lang), type="primary", key="s_predict"):
        values = {"phh2o": ph, "soc": soc, "nitrogen": nitrogen, "sand": sand, "silt": silt, "clay": clay,
                  "cec": cec, "rain_mm": rain, "temp_c": temp}
        label, confidence, probs = predict.suitability(crop, **values)
        st.subheader(f"{t('Crop suitability', lang)}: :{COLOUR[label]}[{t(label, lang)}]")
        st.write(f"Model confidence (Transformer neural network): **{confidence:.0%}** (rainfed: irrigation is not counted)")
        st.caption(t("Probability of each class", lang))
        st.bar_chart(pd.Series(probs).reindex(ORDER))
        compare = predict.all_crops(values)
        st.dataframe(pd.DataFrame([{t("Crop", lang): pretty(c, lang), t("Crop suitability", lang): t(lab, lang),
                                    t("Model confidence", lang): f"{conf:.0%}"} for c, (lab, conf) in compare.items()]),
                     hide_index=True)
        show_tips(tip_query(crop, ph), lang)


def main():
    st.set_page_config(page_title="AgriBot - Soil Health", page_icon="🪱")
    lang = "English"   # the app is English only
    st.title("🪱 " + t("Farmer AgriBot", lang) + " - " + t("Soil Health", lang))
    show_disclaimer(lang)
    tab1, tab2 = st.tabs([t("Crop Suitability Predictor", lang), t("Ask AgriBot", lang)])
    with tab1:
        predictor_tab(lang)
    with tab2:
        chat_tab(lang)


if __name__ == "__main__":   # Streamlit runs this file as __main__
    main()
