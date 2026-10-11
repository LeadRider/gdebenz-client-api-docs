#!/usr/bin/env python3
"""Show nearby fuel stations with availability, queue status and prices."""

import argparse
import json
import math
import sys
import urllib.error
import urllib.parse
import urllib.request

BASE = "https://gdebenz.ru"

STATUS = {
    "yes": "есть топливо",
    "low": "есть топливо",
    "queue": "ОЧЕРЕДЬ",
    "no": "нет топлива",
    "unknown": "нет данных",
    "changing": "меняется",
    "none": "нет данных",
    "dtonly": "только ДТ",
}


def fetch(path, params, timeout=15):
    query = "&".join(f"{k}={urllib.parse.quote(str(v))}" for k, v in params.items())
    url = BASE + path + (("?" + query) if query else "")
    req = urllib.request.Request(url, headers={"User-Agent": "gdebenz-docs-fuel-nearby/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def nearby(lat, lon, radius_km=20):
    data = fetch("/api/nearby", {"lat": lat, "lon": lon, "radius_km": radius_km})
    return data.get("stations", [])


def bbox(lat, lon, radius_km):
    dlat = radius_km / 111.0
    dlon = radius_km / (111.0 * max(math.cos(math.radians(lat)), 0.01))
    return round(lat - dlat, 2), round(lon - dlon, 2), round(lat + dlat, 2), round(lon + dlon, 2)


def stations_prices(lat, lon, radius_km):
    lat1, lon1, lat2, lon2 = bbox(lat, lon, radius_km)
    data = fetch("/api/stations", {"lat1": lat1, "lon1": lon1, "lat2": lat2, "lon2": lon2})
    out = {}
    for s in data if isinstance(data, list) else []:
        osm = s.get("osm_id")
        if osm:
            out[str(osm)] = s.get("prices_now") or {}
    return out


def prices(station, price_map):
    pn = price_map.get(str(station.get("osm_id")))
    if not isinstance(pn, dict):
        return {}
    out = {}
    for fuel, val in pn.items():
        if isinstance(val, dict):
            p = val.get("p")
            if p:
                out[fuel] = p
    return out


def fmt(station, idx, price_map, show_prices=False):
    st = station.get("status", "none")
    label = STATUS.get(st, st)
    fuels = station.get("fuels_now") or station.get("detail") or "-"
    line = (
        f"{idx:>2}. {station.get('brand') or station.get('name')} "
        f"[{label}] {station.get('distance_km')} км\n"
        f"    {station.get('addr') or '(адрес неизвестен)'}\n"
        f"    топливо: {fuels}"
    )
    if show_prices:
        pr = prices(station, price_map)
        if pr:
            line += "  цены: " + ", ".join(f"{f}={p}" for f, p in pr.items())
    return line


def main():
    ap = argparse.ArgumentParser(description="Nearby fuel stations with availability and prices")
    ap.add_argument("lat", type=float, help="latitude")
    ap.add_argument("lon", type=float, help="longitude")
    ap.add_argument("--radius", type=float, default=20, help="radius_km (default 20)")
    ap.add_argument("--limit", type=int, default=20, help="max stations to show")
    ap.add_argument("--prices", action="store_true", help="also show fuel prices")
    ap.add_argument("--json", action="store_true", help="raw JSON output")
    args = ap.parse_args()

    try:
        stations = nearby(args.lat, args.lon, args.radius)
    except urllib.error.HTTPError as e:
        print(f"HTTP {e.code}: {e.reason}", file=sys.stderr)
        return 1
    except Exception as e:  # noqa: BLE001
        print(f"error: {e}", file=sys.stderr)
        return 1

    price_map = {}
    if args.prices or args.json:
        try:
            price_map = stations_prices(args.lat, args.lon, args.radius)
        except Exception:  # noqa: BLE001
            price_map = {}

    if args.json:
        for s in stations:
            s["prices_now"] = price_map.get(str(s.get("osm_id"))) or {}
        print(json.dumps(stations[: args.limit], ensure_ascii=False, indent=2))
        return 0

    if not stations:
        print("Ничего не найдено в радиусе.")
        return 0

    print(f"Найдено {len(stations)} АЗС в радиусе {args.radius} км от ({args.lat}, {args.lon}):\n")
    for i, s in enumerate(stations[: args.limit], 1):
        print(fmt(s, i, price_map, show_prices=args.prices))
    return 0


if __name__ == "__main__":
    sys.exit(main())
