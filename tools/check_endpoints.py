#!/usr/bin/env python3
"""Smoke-test GdeBenz API endpoints discovered via client reverse engineering."""

import argparse
import json
import sys
import urllib.error
import urllib.parse
import urllib.request

BASE = "https://gdebenz.ru"

GET_ENDPOINTS = [
    ("/api/vt", {}, 200),
    ("/api/rt", {}, 200),
    ("/api/cfg", {}, 200),
    ("/api/cities", {"q": "Москва"}, 200),
    ("/api/city/live", {"lat": "55.75", "lon": "37.61"}, 200),
    ("/api/geoip", {}, 200),
    ("/api/reverse-city", {"lat": "55.75", "lon": "37.61"}, 200),
    ("/api/search", {"q": "лукойл"}, 200),
    ("/api/stations", {"lat1": "55.75", "lon1": "37.60", "lat2": "55.80", "lon2": "37.65"}, 200),
    ("/api/nearby", {"lat": "55.75", "lon": "37.70", "radius_km": "20"}, 200),
    ("/api/views", {"ids": "268902927", "st": "1"}, 200),
    ("/api/events", {"lat1": "55.75", "lon1": "37.60", "lat2": "55.80", "lon2": "37.65", "type": "sos"}, 200),
    ("/api/friends", {}, 401),
    ("/api/ref/mine", {}, 401),
]


def fetch(path, params, method="GET", timeout=10):
    query = "&".join(f"{k}={urllib.parse.quote(str(v))}" for k, v in params.items())
    url = BASE + path + (("?" + query) if query else "")
    req = urllib.request.Request(url, method=method)
    req.add_header("User-Agent", "gdebenz-docs-endpoint-check/1.0")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read(2048)
            return resp.status, body
    except urllib.error.HTTPError as e:
        return e.code, e.read(2048)
    except Exception as e:  # noqa: BLE001
        return None, str(e).encode()


def main():
    ap = argparse.ArgumentParser(description="Check GdeBenz API endpoints")
    ap.add_argument("--json", action="store_true", help="machine-readable output")
    ap.add_argument("--timeout", type=int, default=10)
    args = ap.parse_args()

    results = []
    failed = 0
    for path, params, expected in GET_ENDPOINTS:
        status, body = fetch(path, params, timeout=args.timeout)
        snippet = body.decode("utf-8", "replace").strip().replace("\n", " ")[:120]
        ok = status == expected
        if not ok:
            failed += 1
        results.append({"path": path, "status": status, "expected": expected, "ok": ok, "body": snippet})
        if not args.json:
            mark = "OK " if ok else "!! "
            print(f"{mark}{status!s:>4} (exp {expected})  {path}  {snippet}")

    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))

    if not args.json:
        print(f"\n{len(results) - failed}/{len(results)} passed")

    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
