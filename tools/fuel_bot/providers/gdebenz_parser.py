#!/usr/bin/env python3
"""
Универсальный сборщик АЗС с gdebenz.ru
Поддерживает:
- bbox-запросы (/api/stations) с адаптивным разбиением при переполнении
- точечные запросы (/api/nearby) с автоматическим уменьшением радиуса
- расширенный режим detail=1
- ротацию User-Agent из файла ua.txt
- сохранение summary и станций в SQLite
- асинхронность и повторные попытки
"""

import asyncio
import aiohttp
import sqlite3
import json
import time
import argparse
import logging
import random
from typing import List, Tuple, Optional, Dict, Any
from math import ceil
import os

# ================== Настройка ==================
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger(__name__)

# ================== Конфигурация ==================
DEFAULT_LAT_MIN = 41.0
DEFAULT_LAT_MAX = 82.0
DEFAULT_LON_MIN = 19.0
DEFAULT_LON_MAX = 190.0
DEFAULT_STEP = 0.5
DEFAULT_CONCURRENT = 5
DEFAULT_DB = "stations.db"
BASE_URL_STATIONS = "https://gdebenz.ru/api/stations"
BASE_URL_NEARBY = "https://gdebenz.ru/api/nearby"
DEFAULT_USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
MAX_RETRIES = 3
RETRY_BASE_DELAY = 1.0
MAX_STATIONS_PER_REQUEST = 200

# Глобальный список User-Agent (загружается в main)
USER_AGENTS = []

def load_user_agents(file_path: str) -> List[str]:
    """Загружает список User-Agent из файла (по одному на строку)"""
    agents = []
    if os.path.exists(file_path):
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line:
                    agents.append(line)
        if agents:
            logger.info(f"Загружено {len(agents)} User-Agent из {file_path}")
        else:
            logger.warning(f"Файл {file_path} пуст, используется стандартный User-Agent")
            agents = [DEFAULT_USER_AGENT]
    else:
        logger.warning(f"Файл {file_path} не найден, используется стандартный User-Agent")
        agents = [DEFAULT_USER_AGENT]
    return agents

# ================== База данных ==================
def init_db(db_path: str):
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS stations (
            osm_id TEXT PRIMARY KEY,
            name TEXT,
            brand TEXT,
            lat REAL,
            lon REAL,
            addr TEXT,
            status TEXT,
            fuels_now TEXT,
            conflict TEXT,
            detail TEXT,
            confirmations INTEGER,
            confirmations_fresh INTEGER,
            confirmed INTEGER,
            last_at TEXT,
            confidence_base REAL,
            distance_km REAL,
            raw_json TEXT,
            updated_at INTEGER
        )
    ''')
    c.execute('''
        CREATE TABLE IF NOT EXISTS summary_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            lat1 REAL,
            lon1 REAL,
            lon2 REAL,
            lat2 REAL,
            lat REAL,
            lon REAL,
            radius_km REAL,
            yes INTEGER,
            queue INTEGER,
            low INTEGER,
            no INTEGER,
            logged_at INTEGER
        )
    ''')
    conn.commit()
    conn.close()
    logger.info(f"База данных инициализирована: {db_path}")

def save_stations(stations: List[dict], db_path: str):
    if not stations:
        return
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    now = int(time.time())
    for s in stations:
        c.execute('''
            INSERT OR REPLACE INTO stations (
                osm_id, name, brand, lat, lon, addr, status, fuels_now, conflict,
                detail, confirmations, confirmations_fresh, confirmed, last_at, confidence_base,
                distance_km, raw_json, updated_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            s.get("osm_id"),
            s.get("name"),
            s.get("brand"),
            s.get("lat"),
            s.get("lon"),
            s.get("addr"),
            s.get("status"),
            s.get("fuels_now"),
            s.get("conflict"),
            s.get("detail"),
            s.get("confirmations"),
            s.get("confirmations_fresh"),
            1 if s.get("confirmed") else 0,
            s.get("last_at"),
            s.get("confidence_base"),
            s.get("distance_km"),
            json.dumps(s, ensure_ascii=False),
            now
        ))
    conn.commit()
    conn.close()

def save_summary(lat1, lon1, lat2, lon2, lat, lon, radius_km, summary: dict, db_path: str):
    if not summary:
        return
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    c.execute('''
        INSERT INTO summary_log (lat1, lon1, lat2, lon2, lat, lon, radius_km, yes, queue, low, no, logged_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        lat1, lon1, lat2, lon2,
        lat, lon, radius_km,
        summary.get("yes", 0),
        summary.get("queue", 0),
        summary.get("low", 0),
        summary.get("no", 0),
        int(time.time())
    ))
    conn.commit()
    conn.close()

# ================== Генерация bbox ==================
def generate_bboxes(lat_min, lat_max, lon_min, lon_max, step) -> List[Tuple[float, float, float, float]]:
    boxes = []
    lat = lat_min
    while lat < lat_max:
        lon = lon_min
        while lon < lon_max:
            boxes.append((lat, lon, min(lat + step, lat_max), min(lon + step, lon_max)))
            lon += step
        lat += step
    logger.info(f"Сгенерировано {len(boxes)} bbox-квадратов")
    return boxes

# ================== Общий запрос к API с ротацией User-Agent ==================
async def fetch_api(session, url, params, db_path, retry=0):
    # Случайный User-Agent из глобального списка
    user_agent = random.choice(USER_AGENTS) if USER_AGENTS else DEFAULT_USER_AGENT
    headers = {"User-Agent": user_agent, "Accept": "application/json"}
    # Всегда добавляем detail=1 для расширенных данных
    params["detail"] = "1"
    await asyncio.sleep(0.1 + 0.2 * retry)
    try:
        async with session.get(url, params=params, headers=headers, timeout=20) as resp:
            if resp.status == 200:
                data = await resp.json()
                if isinstance(data, dict) and "stations" in data:
                    stations = data.get("stations", [])
                    summary = data.get("summary")
                    return stations, summary
                elif isinstance(data, list):
                    return data, None
                else:
                    return [], None
            else:
                if resp.status in (429, 500, 502, 503, 504) and retry < MAX_RETRIES:
                    delay = RETRY_BASE_DELAY * (2 ** retry)
                    logger.warning(f"Статус {resp.status} для {url}, повтор через {delay:.1f} сек")
                    await asyncio.sleep(delay)
                    return await fetch_api(session, url, params, db_path, retry+1)
                else:
                    logger.error(f"Ошибка {resp.status} для {url}")
                    return [], None
    except asyncio.TimeoutError:
        if retry < MAX_RETRIES:
            delay = RETRY_BASE_DELAY * (2 ** retry)
            logger.warning(f"Таймаут для {url}, повтор через {delay:.1f} сек")
            await asyncio.sleep(delay)
            return await fetch_api(session, url, params, db_path, retry+1)
        else:
            logger.error(f"Таймаут для {url} после {MAX_RETRIES} попыток")
            return [], None
    except Exception as e:
        logger.error(f"Исключение для {url}: {e}")
        return [], None

# ================== Bbox-запрос с адаптивным разбиением ==================
async def fetch_bbox(session, lat1, lon1, lat2, lon2, semaphore, db_path, step):
    async with semaphore:
        params = {"lat1": lat1, "lon1": lon1, "lat2": lat2, "lon2": lon2}
        stations, summary = await fetch_api(session, BASE_URL_STATIONS, params, db_path)
        if stations:
            save_stations(stations, db_path)
        if summary:
            save_summary(lat1, lon1, lat2, lon2, None, None, None, summary, db_path)
        if len(stations) == MAX_STATIONS_PER_REQUEST:
            logger.info(f"Квадрат {lat1},{lon1}-{lat2},{lon2} заполнен, разбиваем на 4")
            mid_lat = (lat1 + lat2) / 2
            mid_lon = (lon1 + lon2) / 2
            sub_boxes = [
                (lat1, lon1, mid_lat, mid_lon),
                (lat1, mid_lon, mid_lat, lon2),
                (mid_lat, lon1, lat2, mid_lon),
                (mid_lat, mid_lon, lat2, lon2)
            ]
            return sub_boxes
        return []

# ================== Nearby-запрос с адаптивным уменьшением радиуса ==================
async def fetch_nearby(session, lat, lon, radius_km, semaphore, db_path):
    async with semaphore:
        params = {"lat": lat, "lon": lon, "radius_km": radius_km}
        stations, summary = await fetch_api(session, BASE_URL_NEARBY, params, db_path)
        if stations:
            save_stations(stations, db_path)
        if summary:
            save_summary(None, None, None, None, lat, lon, radius_km, summary, db_path)
        if len(stations) == MAX_STATIONS_PER_REQUEST:
            logger.info(f"Nearby {lat},{lon} radius {radius_km} заполнен, разбиваем радиус")
            new_radius = radius_km / 2
            offsets = [
                (new_radius / 111.0, 0),
                (-new_radius / 111.0, 0),
                (0, new_radius / (111.0 * 0.7)),
                (0, -new_radius / (111.0 * 0.7))
            ]
            sub_tasks = []
            for dlat, dlon in offsets:
                sub_tasks.append(
                    fetch_nearby(session, lat + dlat, lon + dlon, new_radius, semaphore, db_path)
                )
            await asyncio.gather(*sub_tasks)
        return len(stations)

# ================== Основные функции сбора ==================
async def crawl_bbox(lat_min, lat_max, lon_min, lon_max, step, concurrent, db_path):
    init_db(db_path)
    boxes = generate_bboxes(lat_min, lat_max, lon_min, lon_max, step)
    connector = aiohttp.TCPConnector(limit=concurrent, limit_per_host=concurrent)
    async with aiohttp.ClientSession(connector=connector) as session:
        semaphore = asyncio.Semaphore(concurrent)
        queue = boxes.copy()
        processed = 0
        while queue:
            batch = queue[:100]
            queue = queue[100:]
            tasks = [fetch_bbox(session, *b, semaphore, db_path, step) for b in batch]
            results = await asyncio.gather(*tasks)
            for sub_boxes in results:
                if sub_boxes:
                    queue.extend(sub_boxes)
                processed += 1
            logger.info(f"Bbox обработано {processed} квадратов, очередь: {len(queue)}")
        logger.info("Сбор по bbox завершён")

async def crawl_nearby(cities: List[Tuple[float, float, float]], concurrent, db_path):
    init_db(db_path)
    connector = aiohttp.TCPConnector(limit=concurrent, limit_per_host=concurrent)
    async with aiohttp.ClientSession(connector=connector) as session:
        semaphore = asyncio.Semaphore(concurrent)
        tasks = [fetch_nearby(session, lat, lon, radius, semaphore, db_path) for lat, lon, radius in cities]
        await asyncio.gather(*tasks)
        logger.info("Сбор по городам завершён")

# ================== Точка входа ==================
def main():
    parser = argparse.ArgumentParser(description="Сбор АЗС с gdebenz.ru с ротацией User-Agent")
    parser.add_argument("--mode", choices=["bbox", "nearby", "both"], default="bbox",
                        help="Режим сбора")
    parser.add_argument("--lat-min", type=float, default=DEFAULT_LAT_MIN)
    parser.add_argument("--lat-max", type=float, default=DEFAULT_LAT_MAX)
    parser.add_argument("--lon-min", type=float, default=DEFAULT_LON_MIN)
    parser.add_argument("--lon-max", type=float, default=DEFAULT_LON_MAX)
    parser.add_argument("--step", type=float, default=DEFAULT_STEP)
    parser.add_argument("--concurrent", type=int, default=DEFAULT_CONCURRENT)
    parser.add_argument("--db", type=str, default=DEFAULT_DB)
    parser.add_argument("--ua-file", type=str, default="ua.txt",
                        help="Путь к файлу со списком User-Agent (по одному на строку)")
    args = parser.parse_args()

    # Загружаем User-Agent
    global USER_AGENTS
    USER_AGENTS = load_user_agents(args.ua_file)

    logger.info(f"Запуск с параметрами: {vars(args)}")

    if args.mode in ("bbox", "both"):
        asyncio.run(crawl_bbox(args.lat_min, args.lat_max, args.lon_min, args.lon_max,
                               args.step, args.concurrent, args.db))
    if args.mode in ("nearby", "both"):
        # Пример списка городов (можно загрузить из файла)
        cities = [
            (55.7558, 37.6173, 20),   # Москва
            (59.9343, 30.3351, 20),   # СПб
            (56.8389, 60.6057, 20),   # Екатеринбург
        ]
        asyncio.run(crawl_nearby(cities, args.concurrent, args.db))

if __name__ == "__main__":
    main()
