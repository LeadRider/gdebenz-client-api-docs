import math
import aiohttp
from typing import List, Dict, Any
from database import get_last_prices, get_user_settings, save_station
from providers.openvan import get_prices as get_openvan_prices
from cache import stations as stations_cache
from config import SEARCH_RADIUS, ROUTE_RADIUS_KM

_cached_avg_prices = None

async def get_average_prices() -> Dict[str, float]:
    global _cached_avg_prices
    if _cached_avg_prices is None:
        _cached_avg_prices = await get_openvan_prices()
    return _cached_avg_prices or {}

async def enrich_station(station: Dict[str, Any], user_id: int = None) -> Dict[str, Any]:
    station_id = station.get('id')
    prices_from_db = await get_last_prices(station_id) if station_id else {}
    if prices_from_db:
        station['prices'] = prices_from_db
    else:
        station['prices'] = await get_average_prices()

    if user_id:
        settings = await get_user_settings(user_id)
        fuel_types_str = settings.get('fuel_types', '')
        if fuel_types_str:
            allowed = set(fuel_types_str.split(','))
            allowed = {f.strip() for f in allowed if f.strip()}
            if allowed:
                filtered = {k: v for k, v in station['prices'].items() if k in allowed}
                station['prices'] = filtered

    station.setdefault('rating', 0.0)
    station.setdefault('reviews', 0)
    station.setdefault('queue', 0)
    station.setdefault('is_open', True)
    return station

def build_station_text(station: Dict[str, Any]) -> str:
    name = station.get('name', 'АЗС без названия')
    distance = station.get('distance', 0)
    if distance < 1000:
        dist_str = f"{distance:.0f} м"
    else:
        dist_str = f"{distance/1000:.1f} км"

    is_open = station.get('is_open', True)
    open_status = "🟢 Открыта" if is_open else "🔴 Закрыта"

    queue = station.get('queue', 0)
    queue_text = {0: "Нет", 1: "Маленькая", 2: "Средняя", 3: "Большая"}.get(queue, "Нет")
    queue_emoji = {0: "🟢", 1: "🟡", 2: "🟠", 3: "🔴"}.get(queue, "🟢")

    rating = station.get('rating', 0.0)
    reviews = station.get('reviews', 0)

    text = f"⛽️ {name}\n\n📍 {dist_str}\n🚗 Очередь: {queue_emoji} {queue_text}\n{open_status}\n\n"

    text += "Топливо\n"
    fuel_names = {
        "92": "АИ-92",
        "95": "АИ-95",
        "98": "АИ-98",
        "100": "АИ-100",
        "diesel": "ДТ",
    }
    prices = station.get('prices', {})
    for key, label in fuel_names.items():
        price = prices.get(key)
        if price is not None:
            text += f"{label}: {price:.2f} ₽\n"
        else:
            text += f"{label}: — ₽\n"

    text += f"\n⭐️ Рейтинг: {rating:.1f} ({reviews} оценок)"
    return text

async def get_nearby_stations(lat: float, lon: float, fetcher, limit: int = 10, user_id: int = None) -> List[Dict]:
    stations = await stations_cache.get_cached(lat, lon)
    if stations is None:
        stations = await fetcher(lat, lon, SEARCH_RADIUS)
        for st in stations:
            if st.get('id') is not None:
                await save_station(st)
        await stations_cache.set_cached(lat, lon, stations)
    stations.sort(key=lambda s: s.get('distance', float('inf')))
    enriched = []
    for st in stations[:limit]:
        enriched.append(await enrich_station(st, user_id))
    return enriched

OSRM_URL = "http://router.project-osrm.org/route/v1/driving/{},{};{},{}?overview=full&geometries=geojson"

async def get_route(start_lat, start_lon, end_lat, end_lon):
    url = OSRM_URL.format(start_lon, start_lat, end_lon, end_lat)
    async with aiohttp.ClientSession() as session:
        async with session.get(url) as resp:
            if resp.status != 200:
                return []
            data = await resp.json()
            if data.get('code') != 'Ok':
                return []
            coords = data['routes'][0]['geometry']['coordinates']
            return [(lat, lon) for lon, lat in coords]

def interpolate_points(coords, step_km=5):
    if not coords:
        return []
    step = max(1, len(coords) // 50)
    return coords[::step]

async def get_stations_along_route(start_lat, start_lon, end_lat, end_lon,
                                   radius_km=ROUTE_RADIUS_KM, fetcher=None, limit=50, user_id: int = None):
    if fetcher is None:
        from osm_fetcher import fetch_osm_stations
        fetcher = fetch_osm_stations

    route_coords = await get_route(start_lat, start_lon, end_lat, end_lon)
    if not route_coords:
        return []

    sample_points = interpolate_points(route_coords, step_km=5)
    radius_m = radius_km * 1000
    all_stations = {}
    for lat, lon in sample_points:
        stations = await fetcher(lat, lon, radius_m)
        for st in stations:
            st_id = st.get('id')
            if st_id not in all_stations:
                st['route_distance'] = haversine_km(start_lat, start_lon, st['lat'], st['lon'])
                all_stations[st_id] = st

    sorted_stations = sorted(all_stations.values(), key=lambda s: s.get('route_distance', 0))
    enriched = []
    for st in sorted_stations[:limit]:
        enriched.append(await enrich_station(st, user_id))
    return enriched

def haversine_km(lat1, lon1, lat2, lon2):
    R = 6371
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat/2) ** 2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon/2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c
