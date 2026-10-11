import aiohttp
from config import REQUEST_TIMEOUT

OPENVAN_URL = "https://openvan.camp/api/fuel/prices"

async def get_russia_prices() -> dict:
    timeout = aiohttp.ClientTimeout(total=REQUEST_TIMEOUT)
    try:
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.get(OPENVAN_URL) as resp:
                if resp.status != 200:
                    return {}
                data = await resp.json()
    except Exception:
        return {}

    if not data.get("success"):
        return {}

    countries = data.get("data", {})
    ru = countries.get("RU")
    if not ru:
        return {}

    prices = ru.get("prices", {})
    # Маппинг полей API → наши ключи
    mapping = {
        "92": "gasoline_regular",
        "95": "gasoline",
        "98": "gasoline_super",
        "100": "premium",
        "diesel": "diesel"
    }
    result_prices = {}
    for our_key, api_key in mapping.items():
        value = prices.get(api_key)
        if value is not None:
            result_prices[our_key] = value

    return {
        "country": ru.get("country_name", "Россия"),
        "currency": ru.get("currency", "RUB"),
        "updated_at": ru.get("fetched_at"),
        "prices": result_prices
    }

async def get_prices() -> dict:
    data = await get_russia_prices()
    return data.get("prices", {})

async def get_openvan():
    return await get_russia_prices()
