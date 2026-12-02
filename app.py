"""
Farmer AgriBot - the INTEGRATED app with all 4 parts of the group project:
  IPM (ipm/, unchanged), Soil Health (soil/), Water Conservation (water/), Climate Resilience (climate/)
The sidebar picks the module; tab 1 shows that module's predictor, tab 2 is ONE shared
"Ask AgriBot" chat (chatbot/) for all modules.

Run (from the repo root): streamlit run app.py
"""
import os
import sys
import pandas as pd
import streamlit as st

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from chatbot.chat_ui import chat_tab, load_model, show_disclaimer
from chatbot.kannada import pretty, t
from chatbot.modules import load_module   # imports ipm/, soil/, water/, climate/ side by side


def code_version():
    """Newest change time of the modules' code and models: it changes after a git push."""
    times = [os.path.getmtime(os.path.join(ROOT, folder, sub, name))
             for folder in ["ipm", "soil", "water", "climate"] for sub in ["", "models"]
             if os.path.isdir(os.path.join(ROOT, folder, sub))
             for name in os.listdir(os.path.join(ROOT, folder, sub))
             if name.endswith((".py", ".onnx", ".json", ".joblib"))]
    return max(times)


@st.cache_resource(show_spinner="Loading the 4 modules (first visit only)...")
def load_all(version):
    """Import the 4 modules once; load them again when their code or models change (version)."""
    ipm = {"predict": load_module("ipm", "predict"), "make_dataset": load_module("ipm", "make_dataset"),
           "fetch_data": load_module("ipm", "fetch_data")}
    ipm["predict"].rag.EMBEDDER = load_model()     # IPM's own rag.py shares the same embedding model
    return {"ipm": ipm, "soil": load_module("soil", "app"), "water": load_module("water", "app"),
            "climate": load_module("climate", "app")}


def ipm_predictor_tab(lang, ipm):
    """Pest Risk Predictor, built only from the unchanged ipm/ code (same as ipm/app.py tab 1)."""
    calendar, stages, sites = ipm["make_dataset"].CROP_CALENDAR, ipm["make_dataset"].STAGES, ipm["fetch_data"].SITES
    predict = ipm["predict"]
    c1, c2 = st.columns(2)
    crop = c1.selectbox(t("Crop", lang), list(calendar), format_func=lambda v: pretty(v, lang), key="i_crop")
    stage = c2.selectbox(t("Crop stage", lang), stages, index=1, format_func=lambda v: pretty(v, lang), key="i_stage")
    if "ipm_weather" not in st.session_state:
        st.session_state.ipm_weather = {"temp": 27.0, "humidity": 75.0, "rainfall": 20.0}
    with st.expander("Get the latest real weather for a location (NASA POWER, works worldwide)"):
        place = st.selectbox("Location", ["Type latitude/longitude"] + list(sites), key="i_place")
        if place == "Type latitude/longitude":
            c1, c2 = st.columns(2)
            lat = c1.number_input("Latitude", -90.0, 90.0, 12.97, key="i_lat")
            lon = c2.number_input("Longitude", -180.0, 180.0, 77.59, key="i_lon")
        else:
            _, lat, lon = sites[place]
        if st.button("Load last 7 days of weather", key="i_load"):
            try:
                st.session_state.ipm_weather = predict.latest_week_weather(lat, lon)
                st.success(f"Loaded weather for {st.session_state.ipm_weather['from']} to {st.session_state.ipm_weather['to']}.")
            except Exception as error:
                st.error(f"Could not reach NASA POWER: {error}")
    w = st.session_state.ipm_weather
    c1, c2, c3 = st.columns(3)
    temp = c1.number_input(t("Mean temperature (°C)", lang), -10.0, 50.0, float(w["temp"]))
    humidity = c2.number_input(t("Humidity (%)", lang), 0.0, 100.0, float(w["humidity"]))
    rainfall = c3.number_input(t("Rain this week (mm)", lang), 0.0, 1000.0, float(w["rainfall"]))
    if st.button(t("Predict", lang), type="primary", key="i_predict"):
        risk, confidence, probs = predict.predict_risk(crop, stage, temp, humidity, rainfall)
        colour = {"Low": "green", "Medium": "orange", "High": "red"}[risk]
        st.subheader(f"{t('Pest risk', lang)}: :{colour}[{t(risk, lang)}]")
        st.write(f"{t('Model confidence', lang)}: **{confidence:.0%}**")
        st.bar_chart(pd.Series(probs).reindex(["Low", "Medium", "High"]))
        st.subheader(t("Tips from our documents", lang))
        for tip in predict.ipm_tips(crop):
            st.markdown(f"**{tip['pest']}**: {tip['text']}  \n"
                        f"{t('Source', lang)}: [{tip['title']} - {tip['org']}]({tip['url']})")


st.set_page_config(page_title="Farmer AgriBot", page_icon="🌾")
lang = "English"   # the app is English only
modules = load_all(code_version())
choices = {"Integrated Pest Management (IPM)": ("🐛", "Pest Risk Predictor"),
           "Soil Health": ("🪱", "Crop Suitability Predictor"),
           "Water Conservation": ("💧", "Irrigation Need Predictor"),
           "Climate Resilience": ("🌦️", "Climate Stress Predictor")}
module = st.sidebar.radio(t("Choose a module", lang), list(choices), format_func=lambda m: t(m, lang))
icon, predictor = choices[module]

st.title("🌾 " + t("Farmer AgriBot", lang))
show_disclaimer(lang)
tab1, tab2 = st.tabs([f"{icon} {t(predictor, lang)}", t("Ask AgriBot", lang)])
with tab1:
    if module.startswith("Integrated"):
        ipm_predictor_tab(lang, modules["ipm"])
    elif module == "Soil Health":
        modules["soil"].predictor_tab(lang)
    elif module == "Water Conservation":
        modules["water"].predictor_tab(lang)
    else:
        modules["climate"].predictor_tab(lang)
with tab2:
    chat_tab(lang)
