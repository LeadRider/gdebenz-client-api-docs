from __future__ import annotations

import asyncio
from typing import Optional, Dict, List

import aiohttp

from base import FuelProvider


BASE_URL_NEARBY = "https://gdebenz.ru/api/nearby"
BASE_URL_STATIONS = "https://gdebenz.ru/api/stations"

FUEL_KEYS = {
    "92": "92",
    "95": "95",
    "95+": "95+",
    "98": "98",
    "100": "100",
    "ДТ": "diesel",
    "Газ": "lpg",
    "Газ СПБТ": "lpg",
    "Метан": "cng",
}

BRANDS = {
    "Лукойл": "lukoyl",
    "Роснефть": "rosneft",
    "Газпромнефть": "gazpromneft",
    "Татнефть": "tatneft",
    "Нефтьмагистраль": "neftmagistral",
    "Шелл": "shell",
    "BP": "bp",
    "ТНК": "tnk",
    "Башнефть": "bashneft",
    "Сургутнефтегаз": "surgut",
}


class GdeBenzProvider(FuelProvider):
    name = "gdebenz"

    def __init__(self, detail: bool = True):
        super().__init__()
        self.detail = detail
        self._session: Optional[aiohttp.ClientSession] = None
        self._cookies_ready = False

    async def _get_session(self) -> aiohttp.ClientSession:
        if self._session is None or self._session.closed:
            self._session = aiohttp.ClientSession(
                timeout=aiohttp.ClientTimeout(total=20),
                headers=self.headers,
            )
        return self._session

    async def _warmup(self, session: aiohttp.ClientSession):
        if self._cookies_ready:
            return
        try:
            async with session.get(
                "https://gdebenz.ru/",
                allow_redirects=True,
            ) as resp:
                await resp.read()
            self._cookies_ready = True
        except Exception:
            pass

    async def _get_json(self, url: str, params: Dict) -> Optional[dict]:
        session = await self._get_session()
        await self._warmup(session)
        params = {k: v for k, v in params.items() if v is not None}
        for attempt in range(3):
            try:
                await asyncio.sleep(0.1 + 0.2 * attempt)
                async with session.get(
                    url,
                    params=params,
                    allow_redirects=True,
                ) as resp:
                    if resp.status == 200:
                        return await resp.json()
                    if resp.status in (429, 500, 502, 503, 504):
                        await asyncio.sleep(1.0 * (2 ** attempt))
                        continue
                    return None
            except (aiohttp.ClientError, asyncio.TimeoutError):
                await asyncio.sleep(1.0 * (2 ** attempt))
        return None

    @staticmethod
    def _format_coord(value: float) -> str:
        return f"{value:.2f}"

    @staticmethod
    def parse_prices(station: dict) -> Dict[str, Optional[float]]:
        result = FuelProvider.empty_prices()
        result["95+"] = None
        prices_now = station.get("prices_now") or {}

        for raw_key, entry in prices_now.items():
            key = FUEL_KEYS.get(raw_key)
            if not key:
                continue
            if isinstance(entry, dict):
                price = entry.get("p")
            else:
                price = entry
            price = FuelProvider.normalize_price(price)
            if price is not None:
                result[key] = price

        return result

    @staticmethod
    def parse_station(station: dict) -> dict:
        brand = station.get("brand")
        return {
            "osm_id": station.get("osm_id"),
            "name": station.get("name"),
            "brand": brand,
            "brand_key": BRANDS.get(brand),
            "lat": station.get("lat"),
            "lon": station.get("lon"),
            "addr": station.get("addr"),
            "status": station.get("status"),
            "detail": station.get("detail"),
            "fuels_now": station.get("fuels_now"),
            "conflict": station.get("conflict"),
            "confirmations": station.get("confirmations"),
            "confidence_base": station.get("confidence_base"),
            "last_at": station.get("last_at"),
            "distance_km": station.get("distance_km"),
            "meta": station.get("meta"),
            "prices": GdeBenzProvider.parse_prices(station),
        }

    async def nearby(
        self,
        lat: float,
        lon: float,
        radius_km: float = 5,
    ) -> List[dict]:
        data = await self._get_json(
            BASE_URL_NEARBY,
            {
                "lat": self._format_coord(lat),
                "lon": self._format_coord(lon),
                "radius_km": radius_km,
            },
        )
        if not data:
            return []
        stations = data.get("stations", []) if isinstance(data, dict) else data
        return [self.parse_station(s) for s in stations]

    async def bbox(
        self,
        lat1: float,
        lon1: float,
        lat2: float,
        lon2: float,
    ) -> List[dict]:
        params = {
            "lat1": lat1,
            "lon1": lon1,
            "lat2": lat2,
            "lon2": lon2,
        }
        if self.detail:
            params["detail"] = "1"
        data = await self._get_json(BASE_URL_STATIONS, params)
        if not data:
            return []
        stations = data.get("stations", []) if isinstance(data, dict) else data
        return [self.parse_station(s) for s in stations]

    async def get_prices(self, *args, **kwargs) -> Dict:
        lat = kwargs.get("lat")
        lon = kwargs.get("lon")
        if lat is None or lon is None:
            return {}
        stations = await self.nearby(lat, lon, kwargs.get("radius_km", 5))
        if not stations:
            return {}
        best = None
        for station in stations:
            prices = station.get("prices") or {}
            filled = {k: v for k, v in prices.items() if v is not None}
            if not filled:
                continue
            if best is None or len(filled) > len(best):
                best = filled
        return best or {}

    async def close(self):
        if self._session and not self._session.closed:
            await self._session.close()


async def get_gdebenz(lat: float, lon: float, radius_km: float = 5):
    provider = GdeBenzProvider()
    try:
        return await provider.nearby(lat, lon, radius_km)
    finally:
        await provider.close()
