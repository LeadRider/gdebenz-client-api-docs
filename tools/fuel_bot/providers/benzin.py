import aiohttp
import re
from bs4 import BeautifulSoup
from typing import Optional, Dict


HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36"
}


# =========================
# NORMALIZATION MAP
# =========================
FUEL_MAP = {
    "Аи-92": "92",
    "АИ-92": "92",
    "92": "92",

    "Аи-95": "95",
    "АИ-95": "95",
    "95": "95",

    "Аи-98": "98",
    "98": "98",

    "Аи-100": "100",
    "100": "100",

    "ДТ": "diesel",
    "Дизель": "diesel",

    "Газ": "lpg",
    "Газ СПБТ": "lpg"
}


# =========================
# PARSE ONE PAGE
# =========================
async def parse_station_page(url: str) -> Optional[Dict]:
    """
    Returns:
    {
        "url": str,
        "prices": {
            "92": float,
            "95": float,
            ...
        },
        "source": "fuelprice"
    }
    """

    try:
        timeout = aiohttp.ClientTimeout(total=15)

        async with aiohttp.ClientSession(headers=HEADERS, timeout=timeout) as session:
            async with session.get(url) as resp:
                if resp.status != 200:
                    return None
                html = await resp.text()

        soup = BeautifulSoup(html, "html.parser")
        text = soup.get_text(" ")

        # основной regex (fuelprice формат)
        pattern = r"(Аи-92|Аи-95|Аи-98|Аи-100|ДТ|Газ(?: СПБТ)?)\s+([\d.,]+)"
        matches = re.findall(pattern, text)

        if not matches:
            return None

        prices = {}

        for fuel, price in matches:
            key = FUEL_MAP.get(fuel.strip())
            if not key:
                continue

            try:
                prices[key] = float(price.replace(",", "."))
            except ValueError:
                continue

        if not prices:
            return None

        return {
            "url": url,
            "prices": prices,
            "source": "fuelprice"
        }

    except Exception:
        return None


# =========================
# BATCH PARSER (SAFE MODE)
# =========================
async def parse_many(urls: list[str], delay: float = 2.5):
    """
    аккуратный обход списка АЗС
    """

    results = []

    for url in urls:
        data = await parse_station_page(url)
        if data:
            results.append(data)

        # антибан
        await asyncio.sleep(delay)

    return results


# =========================
# MERGE HELPERS
# =========================
def merge_prices(*sources: dict) -> dict:
    """
    priority: db > fuelprice > openvan
    """

    result = {}

    for src in sources:
        if not src:
            continue
        result.update(src)

    return result


# =========================
# PUBLIC API
# =========================

async def get_benzin(station: dict):
    """
    Возвращает цены с Benzin.
    """

    url = station.get("benzin_url")

    if not url:
        return None

    data = await parse_station_page(url)

    if not data:
        return None

    return data.get("prices")
