import re

import aiohttp
from bs4 import BeautifulSoup

from cache.stations import (
    get_cached_price,
    set_cached_price,
)


HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) "
        "AppleWebKit/537.36 "
        "Chrome/137.0 Safari/537.36"
    )
}


FUEL_MAP = {
    "Аи-92": "92",
    "Аи-95": "95",
    "Аи-98": "98",
    "Аи-100": "100",
    "ДТ": "diesel",
    "Газ": "lpg",
    "Газ СПБТ": "lpg",
}


# ==========================================
# Парсинг страницы FuelPrice
# ==========================================
async def parse_station_page(url: str):
    """
    Возвращает:

    {
        "url": "...",
        "prices": {
            "92": 58.9,
            "95": 63.4,
            "diesel": 69.8
        }
    }
    """

    # Кэш
    cached = await get_cached_price(url)
    if cached:
        return cached

    try:
        timeout = aiohttp.ClientTimeout(total=15)

        async with aiohttp.ClientSession(
            headers=HEADERS,
            timeout=timeout
        ) as session:

            async with session.get(url) as resp:

                if resp.status != 200:
                    return None

                html = await resp.text()

    except Exception:
        return None

    soup = BeautifulSoup(html, "html.parser")
    text = soup.get_text(" ")

    pattern = (
        r"(Аи-92|Аи-95|Аи-98|Аи-100|ДТ|Газ(?: СПБТ)?)"
        r"\s+([\d.,]+)"
    )

    matches = re.findall(pattern, text)

    if not matches:
        return None

    prices = {}

    for fuel, price in matches:

        key = FUEL_MAP.get(fuel)

        if not key:
            continue

        try:
            prices[key] = float(price.replace(",", "."))
        except ValueError:
            continue

    if not prices:
        return None

    result = {
        "url": url,
        "prices": prices,
        "source": "fuelprice",
    }

    await set_cached_price(url, result)

    return result


# ==========================================
# PUBLIC API
# ==========================================
async def get_fuelprice(url: str):
    """
    Главная функция провайдера.
    Именно её импортирует services.py
    """
    return await parse_station_page(url)
