"""
English -> Kannada words for the app labels (bilingual-friendly UI).
Only the labels change; the chatbot notes and answers stay in English.

Use: t("Crop", lang)  ->  "Crop" in English, "ಬೆಳೆ" in Kannada.
(Translations to be checked by a native Kannada speaker.)
"""

KANNADA = {
    # app and modules
    "Language": "ಭಾಷೆ",
    "Farmer AgriBot": "ರೈತ ಅಗ್ರಿಬಾಟ್",
    "Choose a module": "ಒಂದು ವಿಭಾಗ ಆಯ್ಕೆಮಾಡಿ",
    "Integrated Pest Management (IPM)": "ಸಮಗ್ರ ಕೀಟ ನಿರ್ವಹಣೆ (IPM)",
    "Soil Health": "ಮಣ್ಣಿನ ಆರೋಗ್ಯ",
    "Water Conservation": "ನೀರಿನ ಸಂರಕ್ಷಣೆ",
    "Climate Resilience": "ಹವಾಮಾನ ಸಹಿಷ್ಣು ಕೃಷಿ",
    "Pest Risk Predictor": "ಕೀಟ ಅಪಾಯ ಅಂದಾಜು",
    "Crop Suitability Predictor": "ಬೆಳೆ ಸೂಕ್ತತೆ ಅಂದಾಜು",
    "Irrigation Need Predictor": "ನೀರಾವರಿ ಅಗತ್ಯ ಅಂದಾಜು",
    "Climate Stress Predictor": "ಹವಾಮಾನ ಒತ್ತಡ ಅಂದಾಜು",
    "Ask AgriBot": "ಅಗ್ರಿಬಾಟ್‌ಗೆ ಕೇಳಿ",
    "Not an agronomist. No yield guarantee. Consult your local KVK/agriculture officer.":
        "ಇದು ಕೃಷಿ ತಜ್ಞರ ಸಲಹೆಯಲ್ಲ. ಇಳುವರಿಯ ಖಾತರಿ ಇಲ್ಲ. ನಿಮ್ಮ ಸ್ಥಳೀಯ ಕೆವಿಕೆ/ಕೃಷಿ ಅಧಿಕಾರಿಯನ್ನು ಸಂಪರ್ಕಿಸಿ.",
    # inputs
    "Crop": "ಬೆಳೆ", "District": "ಜಿಲ್ಲೆ", "Crop stage": "ಬೆಳೆಯ ಹಂತ", "Month": "ತಿಂಗಳು",
    "Load live data for this district": "ಈ ಜಿಲ್ಲೆಯ ಇತ್ತೀಚಿನ ದತ್ತಾಂಶ ಪಡೆಯಿರಿ",
    "Live data loaded": "ಇತ್ತೀಚಿನ ದತ್ತಾಂಶ ಲಭ್ಯವಾಯಿತು",
    "Could not load live data": "ಇತ್ತೀಚಿನ ದತ್ತಾಂಶ ಪಡೆಯಲು ಆಗಲಿಲ್ಲ",
    "Predict": "ಅಂದಾಜು ಮಾಡಿ",
    "Model confidence": "ಮಾದರಿಯ ವಿಶ್ವಾಸ",
    "Probability of each class": "ಪ್ರತಿ ವರ್ಗದ ಸಂಭವನೀಯತೆ",
    "Tips from our documents": "ನಮ್ಮ ದಾಖಲೆಗಳಿಂದ ಸಲಹೆಗಳು",
    "Source": "ಮೂಲ", "Sources": "ಮೂಲಗಳು",
    "Soil": "ಮಣ್ಣು", "Weather": "ಹವಾಮಾನ",
    "Soil pH": "ಮಣ್ಣಿನ ರಸಸಾರ (pH)",
    "Organic carbon (g/kg)": "ಸಾವಯವ ಇಂಗಾಲ (g/kg)",
    "Nitrogen (g/kg)": "ಸಾರಜನಕ (g/kg)",
    "Sand (%)": "ಮರಳು (%)", "Silt (%)": "ಹೂಳು (%)", "Clay (%)": "ಜೇಡಿ (%)",
    "CEC (cmol/kg)": "ಕ್ಯಾಟಯಾನ್ ವಿನಿಮಯ ಸಾಮರ್ಥ್ಯ (cmol/kg)",
    "Rain in the last 12 months (mm)": "ಕಳೆದ 12 ತಿಂಗಳ ಮಳೆ (ಮಿ.ಮೀ)",
    "Mean temperature (°C)": "ಸರಾಸರಿ ತಾಪಮಾನ (°C)",
    "Max temperature (°C)": "ಗರಿಷ್ಠ ತಾಪಮಾನ (°C)", "Min temperature (°C)": "ಕನಿಷ್ಠ ತಾಪಮಾನ (°C)",
    "Humidity (%)": "ಆರ್ದ್ರತೆ (%)", "Wind (m/s)": "ಗಾಳಿಯ ವೇಗ (m/s)",
    "Sunshine energy (MJ/m²/day)": "ಸೂರ್ಯನ ಶಕ್ತಿ (MJ/m²/ದಿನ)",
    "Rain this week (mm)": "ಈ ವಾರದ ಮಳೆ (ಮಿ.ಮೀ)", "Rain last week (mm)": "ಕಳೆದ ವಾರದ ಮಳೆ (ಮಿ.ಮೀ)",
    "Dry days this week": "ಈ ವಾರದ ಒಣ ದಿನಗಳು",
    "Rain this month (mm)": "ಈ ತಿಂಗಳ ಮಳೆ (ಮಿ.ಮೀ)", "Normal rain (mm)": "ಸಾಮಾನ್ಯ ಮಳೆ (ಮಿ.ಮೀ)",
    "Rainy days": "ಮಳೆಯ ದಿನಗಳು", "Longest dry spell (days)": "ದೀರ್ಘ ಒಣ ಅವಧಿ (ದಿನಗಳು)",
    "Mean max temperature (°C)": "ಸರಾಸರಿ ಗರಿಷ್ಠ ತಾಪಮಾನ (°C)", "Normal max temperature (°C)": "ಸಾಮಾನ್ಯ ಗರಿಷ್ಠ ತಾಪಮಾನ (°C)",
    "Hot days above the crop's limit": "ಬೆಳೆಯ ಮಿತಿಗಿಂತ ಬಿಸಿಯಾದ ದಿನಗಳು",
    "Crop suitability": "ಬೆಳೆ ಸೂಕ್ತತೆ", "Irrigation need": "ನೀರಾವರಿ ಅಗತ್ಯ", "Climate stress": "ಹವಾಮಾನ ಒತ್ತಡ",
    "Pest risk": "ಕೀಟ ಅಪಾಯ",
    "Estimated crop water need this week": "ಈ ವಾರದ ಬೆಳೆಯ ನೀರಿನ ಅಂದಾಜು ಅಗತ್ಯ",
    # classes
    "Low": "ಕಡಿಮೆ", "Medium": "ಮಧ್ಯಮ", "High": "ಹೆಚ್ಚು",
    "Suitable": "ಸೂಕ್ತ", "Moderately suitable": "ಸಾಧಾರಣ ಸೂಕ್ತ", "Not suitable": "ಸೂಕ್ತವಲ್ಲ",
    # crops and stages
    "rice": "ಭತ್ತ", "maize": "ಮೆಕ್ಕೆಜೋಳ", "ragi": "ರಾಗಿ", "finger_millet": "ರಾಗಿ",
    "cotton": "ಹತ್ತಿ", "sugarcane": "ಕಬ್ಬು",
    "seedling": "ಸಸಿ ಹಂತ", "vegetative": "ಬೆಳವಣಿಗೆ ಹಂತ", "flowering": "ಹೂಬಿಡುವ ಹಂತ", "maturity": "ಬಲಿಯುವ ಹಂತ",
    "initial": "ಆರಂಭಿಕ ಹಂತ", "development": "ಬೆಳವಣಿಗೆ ಹಂತ", "mid_season": "ಮಧ್ಯ ಹಂತ (ಹೂಬಿಡುವಿಕೆ)",
    "late_season": "ಕೊನೆಯ ಹಂತ",
    # districts
    "Mandya": "ಮಂಡ್ಯ", "Mysuru": "ಮೈಸೂರು", "Raichur": "ರಾಯಚೂರು", "Dharwad": "ಧಾರವಾಡ",
    "Belagavi": "ಬೆಳಗಾವಿ", "Hassan": "ಹಾಸನ", "Shivamogga": "ಶಿವಮೊಗ್ಗ", "Kalaburagi": "ಕಲಬುರಗಿ",
    "Bengaluru Rural": "ಬೆಂಗಳೂರು ಗ್ರಾಮಾಂತರ",
    # chat
    "Ask in everyday English words, e.g. *my soil is salty* or *monsoon is late, what to sow?* (answers are in English).":
        "ಸರಳ ಇಂಗ್ಲಿಷ್ ಪದಗಳಲ್ಲಿ ಕೇಳಿ, ಉದಾ: *my soil is salty* ಅಥವಾ *monsoon is late, what to sow?* (ಉತ್ತರಗಳು ಇಂಗ್ಲಿಷ್‌ನಲ್ಲಿ).",
    "Ask a farming question": "ಕೃಷಿ ಪ್ರಶ್ನೆ ಕೇಳಿ",
    "Topics we cover that may help (click one below):": "ಸಹಾಯವಾಗಬಹುದಾದ ವಿಷಯಗಳು (ಕೆಳಗೆ ಒಂದನ್ನು ಒತ್ತಿ):",
    "Loading the search model (first visit only, ~30 s)...": "ಹುಡುಕಾಟ ಮಾದರಿ ಲೋಡ್ ಆಗುತ್ತಿದೆ (ಮೊದಲ ಬಾರಿ ಮಾತ್ರ, ~30 ಸೆ)...",
}


def t(text, lang="English"):
    """Return the Kannada label when lang is Kannada (falls back to English if missing)."""
    if lang == "ಕನ್ನಡ":
        return KANNADA.get(text, text)
    return text


def pretty(value, lang="English"):
    """'finger_millet' -> 'Finger millet' (or the Kannada word)."""
    if lang == "ಕನ್ನಡ" and value in KANNADA:
        return KANNADA[value]
    return value.replace("_", " ").capitalize()
