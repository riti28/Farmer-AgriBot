"""
BONUS: one MCP server for the whole AgriBot, so an AI assistant (a desktop AI app, MCP Inspector, ...)
can use the soil, water and climate models and the shared knowledge base.
(The IPM tools stay in ipm/mcp_server.py, unchanged.)

Tools:
  soil_suitability(crop, district, ...)      -> Suitable / Moderately suitable / Not suitable
  irrigation_need(crop, crop_stage, ...)     -> Low / Medium / High + weekly water numbers
  climate_stress(crop, district, month, ...) -> Low / Medium / High
  search_agribot_knowledge(query)            -> best sentences from our notes, with citations

Run:  python mcp_server.py          (starts the server over stdio)
Test: python mcp_server.py --test   (calls every tool once and prints the result; works offline)
"""
import os
import sys
import pandas as pd
from mcp.server.fastmcp import FastMCP

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
from chatbot import rag
from chatbot.modules import load_module

SOIL = load_module("soil", "predict")
WATER = load_module("water", "predict")
CLIMATE = load_module("climate", "predict")
SOIL_WEATHER = pd.read_csv(os.path.join(ROOT, "soil", "data", "weather_yearly.csv"))
DISCLAIMER = "Not an agronomist. No yield guarantee. Consult your local KVK/agriculture officer."
mcp = FastMCP("farmer-agribot")


@mcp.tool()
def soil_suitability(crop: str, district: str, rain_mm: float | None = None, temp_c: float | None = None) -> dict:
    """Rainfed crop suitability for a Karnataka district, from real SoilGrids soil and FAO ECOCROP needs.

    Args:
        crop: one of rice, maize, ragi, cotton, sugarcane
        district: one of Mandya, Mysuru, Raichur, Dharwad, Belagavi, Hassan, Shivamogga, Kalaburagi, Bengaluru Rural
        rain_mm: yearly rainfall in mm (default: the district's 2015-2024 average from NASA POWER)
        temp_c: yearly mean temperature in deg C (default: the district's 2015-2024 average)
    Returns:
        {"suitability", "confidence", "probabilities", "inputs", "disclaimer"}
    """
    past = SOIL_WEATHER[SOIL_WEATHER["district"] == district]
    inputs = {**SOIL.saved_soil(district),
              "rain_mm": rain_mm if rain_mm is not None else round(float(past["rain_mm"].mean()), 1),
              "temp_c": temp_c if temp_c is not None else round(float(past["temp_c"].mean()), 1)}
    label, confidence, probs = SOIL.suitability(crop, **inputs)
    return {"suitability": label, "confidence": round(confidence, 3), "probabilities": probs,
            "inputs": inputs, "disclaimer": DISCLAIMER}


@mcp.tool()
def irrigation_need(crop: str, crop_stage: str, district: str, tmax: float, tmin: float, humidity: float,
                    wind: float, radiation: float, rain_mm: float, rain_prev_week: float = 0.0,
                    dry_days: int = 3) -> dict:
    """Irrigation need for one crop-week, from FAO-56 crop water need and effective rain.

    Args:
        crop: one of rice, maize, ragi, cotton, sugarcane
        crop_stage: one of initial, development, mid_season, late_season
        district: a Karnataka district (see soil_suitability)
        tmax, tmin: mean daily max / min temperature of the week (deg C)
        humidity: mean relative humidity (%); wind: mean wind speed at 2 m (m/s)
        radiation: mean solar radiation (MJ/m2/day); rain_mm: rain in the week (mm)
        rain_prev_week: rain in the week before (mm); dry_days: days with < 1 mm rain this week
    Returns:
        {"irrigation_need", "confidence", "probabilities", "et0_mm", "etc_mm", "net_need_mm", "disclaimer"}
    """
    label, confidence, probs, numbers = WATER.irrigation_need(
        crop, crop_stage, district, tmax, tmin, humidity, wind, radiation, rain_mm, rain_prev_week, dry_days)
    return {"irrigation_need": label, "confidence": round(confidence, 3), "probabilities": probs,
            **numbers, "disclaimer": DISCLAIMER}


@mcp.tool()
def climate_stress(crop: str, district: str, month: int, rain_mm: float, max_dry_spell: int,
                   tmax_mean: float, heat_days: int, rainy_days: int = 5) -> dict:
    """Climate stress of one crop-month compared with the district's 1991-2020 normal.

    Args:
        crop: one of rice, maize, ragi, cotton, sugarcane
        district: a Karnataka district (see soil_suitability)
        month: 1-12; rain_mm: rain in the month (mm); max_dry_spell: longest run of days with < 2.5 mm rain
        tmax_mean: mean daily max temperature (deg C); heat_days: days above the crop's heat limit
        rainy_days: days with >= 2.5 mm rain
    Returns:
        {"climate_stress", "confidence", "probabilities", "rain_deviation_pct", "normals", "disclaimer"}
    """
    normal = CLIMATE.normals(district, month)
    label, confidence, probs, dev = CLIMATE.climate_stress(
        crop, month, rain_mm, normal["normal_rain_mm"], rainy_days, max_dry_spell,
        tmax_mean, normal["normal_tmax"], heat_days)
    return {"climate_stress": label, "confidence": round(confidence, 3), "probabilities": probs,
            "rain_deviation_pct": dev, "normals": normal, "disclaimer": DISCLAIMER}


@mcp.tool()
def search_agribot_knowledge(query: str) -> dict:
    """Search our notes on pests (IPM), soil health, water conservation and climate resilience
    (FAO, ICAR, IMD, Govt of India and Karnataka sources) with hybrid search.

    Args:
        query: a farming question in plain English, e.g. "my soil is salty"
    Returns:
        {"answer": 2-4 best sentences cited [1][2][3] (or "Not in my documents."),
         "citations": [{"doc_id", "title", "org", "url", "score"}, ...],
         "suggestions": closest topics when nothing matched}
    """
    result = rag.answer(query)
    citations = [{k: s[k] for k in ("doc_id", "title", "org", "url", "score")} for s in result["sources"]]
    return {"answer": result["text"], "citations": citations, "suggestions": result["suggestions"]}


if __name__ == "__main__":
    if "--test" in sys.argv:
        print(soil_suitability("ragi", "Mandya"))
        print(irrigation_need("maize", "mid_season", "Raichur", 33, 22, 55, 3, 20, 5))
        print(climate_stress("rice", "Mandya", 7, 40, 16, 30, 0))
        print(search_agribot_knowledge("monsoon is late what should I sow"))
    else:
        mcp.run()  # stdio transport
