# Endpoint Table

This document provides a compact reference of every HTTP endpoint identified during reverse engineering of the public GdeBenz client.

---

## Base URL

```
https://gdebenz.ru
```

---

## Complete Endpoint Table

| Method | Endpoint | Authentication | Description | Status |
|----------|----------|---------------|-------------|--------|
| GET | `/api/vt` | None | Get Visitor Token | ✔ Observed |
| GET | `/api/rt` | None | Get Report Token | ✔ Observed |
| GET | `/api/cfg` | None | Client configuration | ✔ Observed |
| GET | `/api/cities` | None | Search cities | ✔ Observed |
| GET | `/api/city/live` | None | Live city statistics | ✔ Observed |
| GET | `/api/comments/{osm_id}` | Fingerprint (optional) | Station detail; issues CVT | ✔ Observed |
| GET | `/api/geoip` | None | GeoIP lookup | ✔ Observed |
| GET | `/api/reverse-city` | None | Reverse geocoding | ✔ Observed |
| GET | `/api/search` | None | Search stations | ✔ Observed |
| GET | `/api/stations` | None | Load stations within map bounds | ✔ Observed |
| GET | `/api/nearby` | None | Nearby stations | ✔ Observed |
| GET | `/api/views` | None | View statistics | ✔ Observed |
| GET | `/api/trust` | None | Trust information | ✔ Observed |
| GET | `/api/share` | None | Share metadata | ✔ Observed |
| GET | `/api/share-snapshot` | None | Share image | ✔ Observed |
| GET | `/api/pwa` | None | PWA configuration | ✔ Observed |
| GET | `/api/px` | None | Analytics endpoint | ✔ Observed |
| GET | `/api/rum` | None | Real User Monitoring | ✔ Observed |
| GET | `/api/thanks` | None | Thank information | ✔ Observed |
| GET | `/api/thanks/mine` | Fingerprint | Current user thanks | ✔ Observed |
| GET | `/api/station-suggestions/mine` | Fingerprint | User suggestions | ✔ Observed |
| POST | `/api/comments` | VT + Fingerprint | Submit station vote | ✔ Observed |
| POST | `/api/station-not-here` | RT + Fingerprint | Report missing station | ✔ Observed |
| POST | `/api/station-suggestions` | Fingerprint | Submit station suggestion | ✔ Observed |
| POST | `/api/station-suggestions/check` | Fingerprint | Validate suggestion | ✔ Observed |
| POST | `/api/station-suggestions/resolve` | `{"url":"<map-link>"}` | Resolve map link to coordinates | ✔ Observed |

---

## Authentication Matrix

| Endpoint | VT | RT | Fingerprint | Turnstile | GPS |
|----------|:--:|:--:|:-----------:|:---------:|:---:|
| `/api/vt` | ❌ | ❌ | ❌ | ❌ | ❌ |
| `/api/rt` | ❌ | ❌ | ❌ | ❌ | ❌ |
| `/api/cfg` | ❌ | ❌ | ❌ | ❌ | ❌ |
| `/api/cities` | ❌ | ❌ | ❌ | ❌ | ❌ |
| `/api/city/live` | ❌ | ❌ | ❌ | ❌ | ✔ |
| `/api/comments/{osm_id}` | ❌ | ❌ | Optional | ❌ | ❌ |
| `/api/geoip` | ❌ | ❌ | ❌ | ❌ | ❌ |
| `/api/reverse-city` | ❌ | ❌ | ❌ | ❌ | ✔ |
| `/api/search` | ❌ | ❌ | ❌ | ❌ | ❌ |
| `/api/stations` | ❌ | ❌ | ❌ | ❌ | ✔ |
| `/api/nearby` | ❌ | ❌ | ❌ | ❌ | ✔ |
| `/api/views` | ❌ | ❌ | ❌ | ❌ | ❌ |
| `/api/trust` | ❌ | ❌ | ❌ | ❌ | ❌ |
| `/api/share` | ❌ | ❌ | ❌ | ❌ | ❌ |
| `/api/share-snapshot` | ❌ | ❌ | ❌ | ❌ | ❌ |
| `/api/pwa` | ❌ | ❌ | ❌ | ❌ | ❌ |
| `/api/px` | ❌ | ❌ | ❌ | ❌ | ❌ |
| `/api/rum` | ❌ | ❌ | ❌ | ❌ | ❌ |
| `/api/thanks` | ❌ | ❌ | ❌ | ❌ | ❌ |
| `/api/thanks/mine` | ❌ | ❌ | ✔ | ❌ | ❌ |
| `/api/station-suggestions/mine` | ❌ | ❌ | ✔ | ❌ | ❌ |
| `/api/comments` | ✔ | ❌ | ✔ | Optional | Optional |
| `/api/station-not-here` | ❌ | ✔ | ✔ | ❌ | ❌ |
| `/api/station-suggestions` | ❌ | ❌ | ✔ | ❌ | ✔ |
| `/api/station-suggestions/check` | ❌ | ❌ | ✔ | ❌ | ✔ |
| `/api/station-suggestions/resolve` | ❌ | ❌ | ✔ | ❌ | ❌ |

---

## HTTP Methods

| Method | Count |
|---------|------:|
| GET | 21 |
| POST | 5 |

---

## JSON Endpoints

All discovered endpoints communicate using JSON.

| Content-Type |
|--------------|
| `application/json` |

---

## Public Endpoints

Accessible without authentication:

- `/api/vt`
- `/api/rt`
- `/api/cfg`
- `/api/cities`
- `/api/city/live`
- `/api/geoip`
- `/api/reverse-city`
- `/api/search`
- `/api/stations`
- `/api/nearby`
- `/api/views`
- `/api/trust`
- `/api/share`
- `/api/share-snapshot`
- `/api/pwa`
- `/api/px`
- `/api/rum`
- `/api/thanks`
- `/api/comments/{osm_id}`

---

## Protected Endpoints

Require one or more client-generated security mechanisms:

| Endpoint | Protection |
|----------|------------|
| `/api/comments` | Visitor Token, Fingerprint |
| `/api/station-not-here` | Report Token, Fingerprint |
| `/api/thanks/mine` | Fingerprint |
| `/api/station-suggestions` | Fingerprint |
| `/api/station-suggestions/check` | Fingerprint |
| `/api/station-suggestions/mine` | Fingerprint |

---

## Known Response Codes

| Code | Meaning |
|------|---------|
| 200 | OK |
| 400 | Bad Request |
| 401 | Unauthorized |
| 403 | Forbidden |
| 404 | Not Found |
| 409 | Conflict |
| 429 | Too Many Requests |
| 500 | Internal Server Error |
| 503 | Service Unavailable |

---

## Endpoint Categories

### Authentication

- `/api/vt`
- `/api/rt`

### Stations

- `/api/stations`
- `/api/nearby`
- `/api/search`
- `/api/views`
- `/api/trust`

### Voting

- `/api/comments`
- `/api/thanks`
- `/api/thanks/mine`

### Suggestions

- `/api/station-suggestions`
- `/api/station-suggestions/check`
- `/api/station-suggestions/mine`
- `/api/station-suggestions/resolve`

### Reporting

- `/api/station-not-here`

### Location

- `/api/cities`
- `/api/city/live`
- `/api/reverse-city`
- `/api/geoip`

### Sharing

- `/api/share`
- `/api/share-snapshot`

### Service

- `/api/cfg`
- `/api/pwa`
- `/api/px`
- `/api/rum`

---

## Statistics

| Metric | Value |
|--------|------:|
| Total Endpoints | **26** |
| GET Endpoints | **21** |
| POST Endpoints | **5** |
| Public Endpoints | **18** |
| Protected Endpoints | **8** |
| Authentication Tokens | **VT, RT, CVT** |
| Fingerprint Protected | **6** |
| HTTPS Only | **Yes** |
| JSON API | **Yes** |

---

## Notes

- All endpoints were identified through analysis of the public web client (`app.127f4dd831f0.js`) and browser network traffic.
- The table documents observed client behavior only.
- Additional private or administrative endpoints may exist on the server but were not exposed by the public application.
