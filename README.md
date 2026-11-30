# GdeBenz Client API Documentation

Reverse-engineered, client-side behavior specification of **https://gdebenz.ru** - a real-time fuel-station availability map.

Based on DevTools inspection, network tracing and frontend bundle analysis.

![GdeBenzAPI](banner.png)

> ⚠️ **Disclaimer**
>
> This project is **not affiliated with GdeBenz**.
> It documents observed **frontend** behavior, not the backend implementation.
> All endpoints were inferred from browser network traffic and may change without notice.
> Intended for educational, interoperability and reverse-engineering purposes only.

---

## Table of Contents

- [System Overview](#system-overview)
- [Architecture](#architecture)
- [Authentication Model](#authentication-model-anonymous)
- [Core Endpoints](#core-endpoints)
- [Polling Behavior](#polling-behavior)
- [Failure Modes](#failure-modes)
- [Rate Limiting](#rate-limiting-observed)
- [Storage Model](#storage-model)
- [Technologies](#technologies-observed)
- [Documentation Index](#documentation-index)
- [Repository Structure](#repository-structure)

---

## System Overview

The application is a **polling-based real-time map** for fuel-station availability.

Key properties:

- No WebSockets
- No server push
- Heavy polling of `/api/nearby`
- Token-based, anonymous voting system
- Multiple unstable runtime token endpoints

---

## Architecture

```text
Frontend (SPA)
    │  polling loop
    ├─ /api/nearby    (high frequency)
    ├─ /api/stations  (viewport-based)
    ├─ /api/comments  (votes + reports)
    └─ /api/vt, /api/rt (runtime tokens)
    │
    ▼
Backend (stateless REST + cache layer + DDoS protection)
```

---

## Authentication Model (Anonymous)

There is **no user authentication**. The system relies on the following:

### 1. Visitor Fingerprint

- Stored in `localStorage.gas_cid`
- Generated via `getFingerprint()`
- Sent on every mutation endpoint as `fp: "<fingerprint>"`

### 2. Runtime Token - VT

```http
GET /api/vt
```

| Property | Value |
|---|---|
| Response time | 0.5s - 9s |
| Reliability | intermittent `504 Gateway Timeout` |
| Frontend | retries implicitly |
| Required for | voting |

Response:

```json
{
  "vt": "string",
  "ttl": 1800
}
```

> ❌ Not reliable under load.
> ❌ Can block the voting flow if not cached.
> ✔ Must be **reused**, not re-fetched per request.

### 3. Runtime Token - RT

```http
GET /api/rt
```

- Fast (`<100ms` typical), occasional slow spikes
- Used as a request header:

```http
X-RT: <token>
```

### 4. Cloudflare Turnstile (optional)

Used only for selected mutation flows:

```json
{ "cf": "<turnstile-token>" }
```

---

## Core Endpoints

### `GET /api/nearby`

Returns nearby gas stations.

| Param | Description |
|---|---|
| `lat` | Latitude |
| `lon` | Longitude |
| `radius_km` | Search radius |

Example:

```http
GET /api/nearby?lat=55.75&lon=38.70&radius_km=20
```

Observed behavior:

- High-frequency polling (map drag / state updates)
- Duplicate requests are common
- No request deduplication
- `_=` cache-buster often appended

Characteristics: ✔ fast (10–200 ms) · ❌ heavily spammed · ❌ no debounce.

### `GET /api/stations`

Viewport-based station loader.

| Param | Description |
|---|---|
| `lat1`, `lon1` | Bounding box corner |
| `lat2`, `lon2` | Bounding box corner |

Observed behavior: slow (1–4 s), occasional `504` under load, triggered on viewport changes.

### `GET /api/search`

Search stations by query.

```http
GET /api/search?q=lukoil
```

### `GET /api/views`

Aggregated view counters for stations.

### `GET /api/comments/:osm_id`

Returns station votes / comments.

### `POST /api/comments`

Vote submission endpoint.

```json
{
  "osm_id": "string",
  "name": "string",
  "lat": 0,
  "lon": 0,
  "status": "yes|no|queue|low",
  "text": "",
  "fp": "fingerprint",
  "vt": "vt-token",
  "cf": "turnstile-token"
}
```

Status meanings:

| Value | Meaning |
|---|---|
| `yes` | Fuel available |
| `no` | No fuel |
| `queue` | Queue |
| `low` | Low fuel |

Known issues: requires a valid VT token, may fail if VT expired, subject to a duplicate-vote cooldown (`409`).

### `POST /api/share-snapshot`

Generates a station map snapshot image. Slow (2–5 s), used by the sharing UI.

### `GET /api/thanks`

User engagement tracking endpoint.

> A full endpoint reference is available in [`docs/endpoints.md`](docs/endpoints.md).

---

## Polling Behavior

The frontend aggressively re-fetches data.

Observed loop:

- `/api/nearby` → repeated calls on every UI update
- `/api/stations` → triggered on viewport change
- `/api/comments` → triggered on station focus
- `/api/vt` → retry-based token fetch

Issues observed:

- Duplicate identical requests
- Parallel overlapping requests
- No `AbortController` usage
- No request deduplication
- Cache-busting parameter `_=` frequently used

---

## Failure Modes

### `/api/vt`

| Issue | Behavior |
|---|---|
| Timeout | `504` |
| Slow response | up to 9 s |
| Retry | implicit frontend retry |

### `/api/stations`

| Issue | Behavior |
|---|---|
| Overload | `504` |
| Heavy query | 1–4 s latency |

---

## Rate Limiting (Observed)

- No explicit client-side limit
- Backend likely protected by **DDoS-Guard**
- Bursts tolerated but throttled server-side

---

## Storage Model

| Key | Purpose |
|---|---|
| `gas_cid` | Fingerprint |
| `gas_votes` | Cached votes |
| `gas_votes_t` | Timestamps |
| `gas_theme` | UI theme |
| `gas_impact` | User score |

---

## Technologies (Observed)

- Vanilla JS SPA
- Leaflet map engine
- Marker clustering
- DDoS-Guard protection layer
- Yandex Metrica tracking
- Cloudflare Turnstile
- Service Worker caching
- Heavy polling architecture (no push channel)

### Key Behavioral Summary

This system is best described as:

> A **polling-heavy real-time map frontend** with an **unstable, token-protected mutation layer**.

Not:

- ❌ a pure REST API
- ❌ a stable backend contract
- ❌ an event-driven system

---

## Documentation Index

| Document | Description |
|---|---|
| [`api.md`](docs/api.md) | API overview and endpoint reference |
| [`architecture.md`](docs/architecture.md) | System and layer architecture |
| [`authentication.md`](docs/authentication.md) | Anonymous auth and token flow |
| [`changelog.md`](docs/changelog.md) | Version history |
| [`chats.md`](docs/chats.md) | Driver chat system (city, brand, road channels) |
| [`client-behavior.md`](docs/client-behavior.md) | Observed client runtime behavior |
| [`config.md`](docs/config.md) | Client feature-flag configuration (`/api/cfg`) |
| [`constants.md`](docs/constants.md) | Frontend constants and enums |
| [`data-models.md`](docs/data-models.md) | Payload and data model reference |
| [`endpoints.md`](docs/endpoints.md) | Full endpoint reference |
| [`endpoints-table.md`](docs/endpoints-table.md) | Endpoint / auth quick-reference tables |
| [`errors.md`](docs/errors.md) | Error codes and details |
| [`examples.md`](docs/examples.md) | Request / response examples |
| [`functions.md`](docs/functions.md) | Important frontend functions |
| [`headers.md`](docs/headers.md) | HTTP headers used by the client |
| [`network-flow.md`](docs/network-flow.md) | Request lifecycle and sequencing |
| [`objects.md`](docs/objects.md) | Domain object reference |
| [`polling-behavior.md`](docs/polling-behavior.md) | Polling loop characteristics |
| [`prices.md`](docs/prices.md) | Fuel price submission (`/api/price`) |
| [`reliability.md`](docs/reliability.md) | Failure modes and stability notes |
| [`requests.md`](docs/requests.md) | Request payload reference |
| [`responses.md`](docs/responses.md) | Response format reference |
| [`reverse-engineering.md`](docs/reverse-engineering.md) | Methodology and findings |
| [`routing.md`](docs/routing.md) | Route building and routing providers |
| [`security.md`](docs/security.md) | Protection mechanisms |
| [`state.md`](docs/state.md) | Runtime state variables |
| [`storage.md`](docs/storage.md) | Browser storage keys |
| [`tokens.md`](docs/tokens.md) | Token reference |
| [`trust-eco.md`](docs/trust-eco.md) | Trust badges and eco contribution system |

---

## Repository Structure

```text
.
├── README.md
├── LICENSE
└── docs/
    ├── api.md
    ├── architecture.md
    ├── authentication.md
    ├── changelog.md
    ├── chats.md
    ├── client-behavior.md
    ├── config.md
    ├── constants.md
    ├── data-models.md
    ├── endpoints.md
    ├── endpoints-table.md
    ├── errors.md
    ├── examples.md
    ├── functions.md
    ├── headers.md
    ├── network-flow.md
    ├── objects.md
    ├── polling-behavior.md
    ├── prices.md
    ├── reliability.md
    ├── requests.md
    ├── responses.md
    ├── reverse-engineering.md
    ├── routing.md
    ├── security.md
    ├── state.md
    ├── storage.md
    ├── tokens.md
    └── trust-eco.md
```

---

## Notes

This document describes observed runtime behavior only. Backend validation rules, ranking algorithms and moderation logic are not exposed and remain server-side.
