"""Agent tools. The calculator never contains rates: it only scales an OFFICIAL rate given to it."""
import sqlite3, requests
from datetime import datetime
import config

ACRES_PER = {"acre": 1.0, "acres": 1.0, "hectare": 2.47105, "hectares": 2.47105, "ha": 2.47105,
             "perch": 1 / 160, "perches": 1 / 160}

def to_acres(size: float, unit: str) -> float:
    if size <= 0:
        raise ValueError("field size must be positive")
    try:
        return size * ACRES_PER[unit.lower()]
    except KeyError:
        raise ValueError(f"unknown unit: {unit}")

def fertiliser_calculator(rate_kg_per_acre: float, field_size: float, unit: str = "acres") -> dict:
    """Scale an official per-acre rate (from a cited document) to the farmer's field."""
    if rate_kg_per_acre < 0:
        raise ValueError("rate cannot be negative")
    acres = to_acres(field_size, unit)
    return {"acres": round(acres, 4), "total_kg": round(rate_kg_per_acre * acres, 2)}

def weather_tool(lat=config.DEFAULT_LAT, lon=config.DEFAULT_LON, days=7) -> dict:
    """Forecast from Open-Meteo (free, no key)."""
    r = requests.get("https://api.open-meteo.com/v1/forecast", timeout=20, params={
        "latitude": lat, "longitude": lon, "forecast_days": days, "timezone": "Asia/Colombo",
        "daily": "precipitation_sum,precipitation_probability_max,temperature_2m_max,temperature_2m_min"})
    r.raise_for_status()
    return r.json()["daily"]

def _db():
    con = sqlite3.connect(config.DB_PATH)
    con.execute("""CREATE TABLE IF NOT EXISTS officer_requests(
        id INTEGER PRIMARY KEY, created_at TEXT, summary TEXT, details TEXT, synthetic INTEGER)""")
    return con

def prepare_officer_request(summary: str, details: str) -> dict:
    """Draft only - changes nothing. The UI shows this and asks the user to confirm."""
    return {"summary": summary, "details": details, "status": "awaiting_confirmation"}

def save_officer_request(draft: dict, confirmed: bool, synthetic: bool = True) -> dict:
    """Writes to SQLite ONLY if confirmed is True."""
    if not confirmed:
        return {"saved": False, "reason": "user has not confirmed"}
    con = _db()
    cur = con.execute("INSERT INTO officer_requests(created_at,summary,details,synthetic) VALUES(?,?,?,?)",
                      (datetime.now().isoformat(timespec="seconds"), draft["summary"], draft["details"], int(synthetic)))
    con.commit(); con.close()
    return {"saved": True, "id": cur.lastrowid}
