"""
BONUS: one MCP server for the whole AgriBot, so an AI assistant (a desktop AI app, MCP Inspector, ...)
can use the soil, water and climate models and the shared knowledge base.
(The IPM tools stay in ipm/mcp_server.py, unchanged.)

Tools:
  soil_suitability(crop, district, ...)      -> Suitable / Moderately suitable / Not suitable (Transformer)
  irrigation_need(crop, crop_stage, ...)     -> Low / Medium / High + weekly water numbers (LSTM)
  climate_stress(crop, district, ...)        -> Low / Medium / High (1D CNN)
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
    """Rainfed crop suitability for a Karnataka district from a Transformer neural network,
    using real SoilGrids soil and FAO ECOCROP crop needs.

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
def irrigation_need(crop: str, crop_stage: str, district: str, year: int | None = None, week: int | None = None) -> dict:
    """Irrigation need for one crop-week from an LSTM neural network that reads 14 days of daily weather.

    Args:
        crop: one of rice, maize, ragi, cotton, sugarcane
        crop_stage: one of initial, development, mid_season, late_season
        district: a Karnataka district (see soil_suitability)
        year, week: a past week (2015-2024, week 1-52); leave empty for the latest 14 days (NASA POWER, live)
    Returns:
        {"irrigation_need", "confidence", "probabilities", "et0_mm", "rain_mm", "etc_mm", "net_need_mm", "disclaimer"}
    """
    days = WATER.past_days(district, year, week) if year and week else WATER.latest_days(district)
    label, confidence, probs, numbers = WATER.irrigation_need(crop, crop_stage, days)
    return {"irrigation_need": label, "confidence": round(confidence, 3), "probabilities": probs,
            **numbers, "disclaimer": DISCLAIMER}


@mcp.tool()
def climate_stress(crop: str, district: str, year: int | None = None, month: int | None = None) -> dict:
    """Climate stress of one crop-month from a 1D CNN that reads the daily rain and max temperature,
    compared with the district's 1991-2020 normal.

    Args:
        crop: one of rice, maize, ragi, cotton, sugarcane
        district: a Karnataka district (see soil_suitability)
        year, month: a past month (1991-2024); leave empty for the latest 30 days (NASA POWER, live)
    Returns:
        {"climate_stress", "confidence", "probabilities", "summary" (rain vs normal, dry spell, heat days), "disclaimer"}
    """
    if year and month:
        days = CLIMATE.past_month(district, year, month)
    else:
        days = CLIMATE.latest_days(district)
        month = int(days["date"].iloc[-1].month)
    label, confidence, probs, summary = CLIMATE.climate_stress(crop, district, month, days["PRECTOTCORR"], days["T2M_MAX"])
    return {"climate_stress": label, "confidence": round(confidence, 3), "probabilities": probs,
            "summary": summary, "disclaimer": DISCLAIMER}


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
        print(irrigation_need("maize", "mid_season", "Raichur", 2019, 14))
        print(climate_stress("rice", "Raichur", 2023, 7))
        print(search_agribot_knowledge("monsoon is late what should I sow"))
    else:
        mcp.run()  # stdio transport
