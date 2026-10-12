import aiohttp
import math
from config import REQUEST_TIMEOUT, HEADERS

GDEBENZ_BASE = "https://gdebenz.ru"
STATUS_MAP = {
    "yes": "есть топливо",
    "low": "есть топливо",
    "queue": "ОЧЕРЕДЬ",
    "no": "нет топлива",
    "unknown": "нет данных",
    "changing": "меняется",
    "none": "нет данных",
    "dtonly": "только ДТ",
}
QUEUE_BY_STATUS = {"queue": 3, "no": 3, "low": 1}


def _bbox(lat, lon, radius_km):
    dlat = radius_km / 111.0
    dlon = radius_km / (111.0 * max(math.cos(math.radians(lat)), 0.01))
    return round(lat - dlat, 2), round(lon - dlon, 2), round(lat + dlat, 2), round(lon + dlon, 2)


async def _get(session, path, params):
    url = GDEBENZ_BASE + path
    async with session.get(url, params=params) as resp:
        if resp.status != 200:
            return None
        return await resp.json()


async def _stations_prices(session, lat, lon, radius_km):
    lat1, lon1, lat2, lon2 = _bbox(lat, lon, radius_km)
    data = await _get(session, "/api/stations", {
        "lat1": lat1, "lon1": lon1, "lat2": lat2, "lon2": lon2,
    })
    out = {}
    if isinstance(data, list):
        for s in data:
            osm = s.get("osm_id")
            if osm:
                out[str(osm)] = s.get("prices_now") or {}
    return out


def _map_prices(pn):
    out = {}
    if isinstance(pn, dict):
        for fuel, val in pn.items():
            if isinstance(val, dict) and val.get("p"):
                key = "diesel" if fuel in ("ДТ", "DT", "diesel") else fuel
                out[key] = val["p"]
    return out


async def fetch_gdebenz_stations(lat, lon, radius_m=5000, limit=50):
    radius_km = max(radius_m / 1000.0, 0.5)
    timeout = aiohttp.ClientTimeout(total=REQUEST_TIMEOUT)
    try:
        async with aiohttp.ClientSession(timeout=timeout, headers=HEADERS) as session:
            data = await _get(session, "/api/nearby", {
                "lat": round(lat, 2), "lon": round(lon, 2), "radius_km": round(radius_km, 2),
            })
            stations = (data or {}).get("stations", []) if isinstance(data, dict) else []
            price_map = await _stations_prices(session, lat, lon, radius_km)
    except Exception:
        return []

    result = []
    for s in stations:
        osm = str(s.get("osm_id"))
        status = s.get("status")
        dist_km = s.get("distance_km") or 0
        result.append({
            "id": osm,
            "name": s.get("brand") or s.get("name") or "АЗС",
            "address": s.get("addr") or "",
            "lat": s.get("lat"),
            "lon": s.get("lon"),
            "distance": dist_km * 1000,
            "prices": _map_prices(price_map.get(osm)),
            "queue": QUEUE_BY_STATUS.get(status, 0),
            "is_open": status != "no",
            "status": status,
            "status_text": STATUS_MAP.get(status, status),
            "fuels_now": s.get("fuels_now") or "",
        })
    result.sort(key=lambda x: x["distance"])
    return result[:limit]
