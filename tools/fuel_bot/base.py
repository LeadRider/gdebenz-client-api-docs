from __future__ import annotations

import aiohttp
from abc import ABC, abstractmethod
from typing import Optional, Dict, Any


HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (X11; Linux x86_64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/137.0 Safari/537.36"
    ),
    "Accept": "application/json,text/html,*/*",
    "Accept-Language": "ru,en;q=0.9",
}


class FuelProvider(ABC):
    """
    Базовый класс для всех провайдеров цен.

    Все провайдеры должны вернуть словарь вида:

    {
        "92": float,
        "95": float,
        "98": float,
        "100": float,
        "diesel": float,
        "lpg": float,
        "cng": float,
    }

    или {}
    """

    name = "base"

    timeout = aiohttp.ClientTimeout(total=15)

    def __init__(self):
        self.headers = HEADERS

    async def request(
        self,
        url: str,
        *,
        method: str = "GET",
        **kwargs,
    ) -> Optional[str]:
        """
        Получение текста страницы.
        """

        try:
            async with aiohttp.ClientSession(
                timeout=self.timeout,
                headers=self.headers,
            ) as session:

                async with session.request(
                    method,
                    url,
                    **kwargs,
                ) as resp:

                    if resp.status != 200:
                        return None

                    return await resp.text()

        except Exception:
            return None

    async def request_json(
        self,
        url: str,
        *,
        method: str = "GET",
        **kwargs,
    ) -> Optional[Dict[str, Any]]:
        """
        Получение JSON.
        """

        try:
            async with aiohttp.ClientSession(
                timeout=self.timeout,
                headers=self.headers,
            ) as session:

                async with session.request(
                    method,
                    url,
                    **kwargs,
                ) as resp:

                    if resp.status != 200:
                        return None

                    return await resp.json()

        except Exception:
            return None

    @staticmethod
    def normalize_price(value) -> Optional[float]:
        """
        Приведение цены к float.
        """

        if value is None:
            return None

        if isinstance(value, (int, float)):
            return float(value)

        value = (
            str(value)
            .replace(",", ".")
            .replace("₽", "")
            .replace("руб.", "")
            .replace("руб", "")
            .strip()
        )

        try:
            return float(value)
        except Exception:
            return None

    @staticmethod
    def empty_prices() -> Dict[str, Optional[float]]:
        return {
            "92": None,
            "95": None,
            "98": None,
            "100": None,
            "diesel": None,
            "lpg": None,
            "cng": None,
        }

    @staticmethod
    def merge(*sources: Dict) -> Dict:
        """
        Объединение нескольких источников.

        Первый источник имеет наибольший приоритет.
        """

        result = FuelProvider.empty_prices()

        for source in reversed(sources):
            if not source:
                continue

            for key, value in source.items():
                if value is not None:
                    result[key] = value

        return result

    @abstractmethod
    async def get_prices(self, *args, **kwargs) -> Dict:
        """
        Должен быть реализован в наследнике.
        """
        raise NotImplementedError