#!/usr/bin/env python3
"""Show nearby fuel stations with availability, queue status and prices."""

import argparse
import json
import sys
import urllib.error
import urllib.parse
import urllib.request

BASE = "https://gdebenz.ru"
OPENVAN_URL = "https://openvan.camp/api/fuel/prices"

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


def openvan_prices(timeout=15):
    req = urllib.request.Request(
        OPENVAN_URL, headers={"User-Agent": "gdebenz-docs-fuel-nearby/1.0"}
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if not data.get("success"):
        return {}
    ru = (data.get("data") or {}).get("RU")
    if not ru:
        return {}
    prices = ru.get("prices") or {}
    mapping = {
        "92": "gasoline_regular",
        "95": "gasoline",
        "98": "gasoline_super",
        "100": "premium",
        "diesel": "diesel",
    }
    out = {}
    for our_key, api_key in mapping.items():
        value = prices.get(api_key)
        if value is not None:
            out[our_key] = value
    return out


def prices(station):
    pn = station.get("prices_now")
    if not isinstance(pn, dict):
        return {}
    out = {}
    for fuel, val in pn.items():
        if isinstance(val, dict):
            p = val.get("p") or val.get("price")
            if p:
                out[fuel] = p
    return out


def fmt(station, idx, show_prices=False):
    st = station.get("status", "none")
    label = STATUS.get(st, st)
    fuels = station.get("fuels_now") or "-"
    line = (
        f"{idx:>2}. {station.get('brand') or station.get('name')} "
        f"[{label}] {station.get('distance_km')} км\n"
        f"    {station.get('addr') or '(адрес неизвестен)'}\n"
        f"    топливо: {fuels}"
    )
    if show_prices:
        pr = prices(station)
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
    ap.add_argument("--openvan", action="store_true", help="show average RU prices from openvan.camp")
    ap.add_argument("--json", action="store_true", help="raw JSON output")
    args = ap.parse_args()

    if args.openvan:
        try:
            ov = openvan_prices()
        except Exception as e:  # noqa: BLE001
            print(f"error: {e}", file=sys.stderr)
            return 1
        if args.json:
            print(json.dumps(ov, ensure_ascii=False, indent=2))
            return 0
        if not ov:
            print("Нет данных openvan.camp.")
            return 0
        print("Средние цены по России (openvan.camp):")
        for fuel, price in ov.items():
            print(f"  {fuel}: {price}")
        return 0

    try:
        stations = nearby(args.lat, args.lon, args.radius)
    except urllib.error.HTTPError as e:
        print(f"HTTP {e.code}: {e.reason}", file=sys.stderr)
        return 1
    except Exception as e:  # noqa: BLE001
        print(f"error: {e}", file=sys.stderr)
        return 1

    if args.json:
        print(json.dumps(stations[: args.limit], ensure_ascii=False, indent=2))
        return 0

    if not stations:
        print("Ничего не найдено в радиусе.")
        return 0

    print(f"Найдено {len(stations)} АЗС в радиусе {args.radius} км от ({args.lat}, {args.lon}):\n")
    for i, s in enumerate(stations[: args.limit], 1):
        print(fmt(s, i, show_prices=args.prices))
    return 0


if __name__ == "__main__":
    sys.exit(main())
