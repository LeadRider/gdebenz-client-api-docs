import aiohttp
import math
import asyncio
from config import OVERPASS_URL, HEADERS

async def fetch_osm_stations(lat, lon, radius_m=5000, limit=50):
    overpass_query = f"""
    [out:json];
    (
      node["amenity"="fuel"](around:{radius_m},{lat},{lon});
      way["amenity"="fuel"](around:{radius_m},{lat},{lon});
      relation["amenity"="fuel"](around:{radius_m},{lat},{lon});
    );
    out center;
    """
    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(
                OVERPASS_URL,
                data=overpass_query,
                headers=HEADERS,
                timeout=10
            ) as resp:
                if resp.status != 200:
                    return []
                data = await resp.json()
                stations = []
                for el in data.get("elements", []):
                    if "center" in el:
                        clat = el["center"]["lat"]
                        clon = el["center"]["lon"]
                    elif "lat" in el and "lon" in el:
                        clat = el["lat"]
                        clon = el["lon"]
                    else:
                        continue
                    dist = haversine(lat, lon, clat, clon)
                    stations.append({
                        "id": el.get("id"),
                        "name": el.get("tags", {}).get("name", "АЗС"),
                        "address": el.get("tags", {}).get("addr:full", ""),
                        "lat": clat,
                        "lon": clon,
                        "distance": dist,
                    })
                stations.sort(key=lambda s: s["distance"])
                return stations[:limit]
    except (aiohttp.ClientError, asyncio.TimeoutError):
        return []

def haversine(lat1, lon1, lat2, lon2):
    R = 6371000
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat/2) ** 2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c
