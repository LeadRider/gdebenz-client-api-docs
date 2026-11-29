# Endpoints

This document describes all HTTP endpoints discovered during reverse engineering of the public GdeBenz web client.

> **Disclaimer**
>
> These endpoints were identified from publicly accessible JavaScript (`app.127f4dd831f0.js`) and browser network traffic. This documentation reflects observed client behavior only.

---

## Base URL

```
https://gdebenz.ru
```

---

## Endpoint Summary

| Method | Endpoint | Description |
|---------|----------|-------------|
| GET | /api/vt | Get Visitor Token |
| GET | /api/rt | Get Report Token |
| GET | /api/cfg | Load client configuration |
| GET | /api/ad/slot | Ad slot config `?cid=&pv=` (cache:no-store) |
| POST | /api/ad/event | Ad impression/click `{cid,fmt,kind,tok,event_id,geo_city}` (keepalive) |
| GET | /api/cities | Search cities |
| GET | /api/city/live | Live city statistics |
| GET | /api/geoip | GeoIP lookup |
| GET | /api/reverse-city | Reverse geocoding |
| GET | /api/search | Station search |
| GET | /api/stations | Load stations |
| GET | /api/nearby | Nearby stations |
| GET | /api/views | Station view statistics |
| GET | /api/trust | Trust information |
| POST | /api/eco | Submit eco/parking report `{osm_id,cls,fp,vt,...}` — 403 `cvt_required` without token |
| POST | /api/eco/undo | Undo own eco mark `{osm_id,fp}` |
| GET | /api/eco/{osm_id} | Eco state for station |
| GET | /api/friends | Friends list / status — anonymous **`401 {"detail":"unauthorized"}`** (auth required) |
| GET | /api/share | Share metadata |
| GET | /api/share-snapshot | Share image snapshot |
| GET | /api/pwa | Progressive Web App configuration |
| POST | /api/px | Analytics/pageview beacon `{t,v,e}` (sendBeacon, keepalive) |
| POST | /api/views | Batched view counters `{v:{osm:count}}` (sendBeacon, every 30s) |
| GET | /api/rum | Real User Monitoring |
| GET | /api/events | SOS/marks in bbox `?lat1,lon1,lat2,lon2&type=sos` |
| GET | /api/events | Own marks `?mine=sos` |
| POST | /api/events | Create SOS `{type:"sos",lat,lon,note}` / view `{view:id}` / delete `{del:id}` |
| GET | /api/thanks | Thank status |
| GET | /api/thanks/mine | User thank history |
| GET | /api/station-suggestions/mine | User suggestions |
| POST | /api/comments | Submit vote |
| POST | /api/station-not-here | Report missing station |
| POST | /api/station-suggestions | Submit station suggestion |
| POST | /api/station-suggestions/check | Validate suggestion |
| POST | /api/station-suggestions/resolve | Resolve suggestion |

---

## GET /api/ad/slot

Returns ad slot config for a city. No slot when `hide`/`!ad`.

```
GET /api/ad/slot?cid=<city>&pv=<pageview>
```

Response fields: `geo_in`, `cap_free`, `hide`, `ad` (`left`, `kv`, `erid`, `start`, `view.ratio_pct`).

## POST /api/ad/event

Ad impression/click beacon, `keepalive:true`.

```json
{ "cid":"...", "fmt":"format_1", "kind":"show|click", "tok":"...", "event_id":"...", "geo_city":"..." }
```

## GET /api/vt

Returns a Visitor Token used for vote submission.

### Request

```
GET /api/vt
```

### Response

```json
{
    "vt":"5a57ca1e4120d0da4ba2bca2",
    "ttl":1800
}
```

- 24-char hex, TTL 1800 s (30 min).

Runtime variable

```javascript
window.__VT
```

---

## GET /api/rt

Returns the Report Token.

### Request

```
GET /api/rt
```

### Response

```json
{
    "rt":"1bd7f6b15eb6c8b0cc7a1891",
    "ttl":1800
}
```

- 24-char hex, TTL 1800 s (30 min). Same shape as `/api/vt`.

Runtime variable

```javascript
window.__RT
```

---

## GET /api/cfg

Downloads runtime configuration (`cache:"no-store"`, timeout 6 s). Exposes flags to `window.__cfg*`.

### Request

```
GET /api/cfg
```

Observed sample: `{"live":false,"ct":"","su":true,"edit":true,"rb":true,"ssd":true,"vw":true,"pick":true,"conf":true,"fr":true,"prices":{"show":true,"min":55.0,"max":250.0}}`

| Field | Meaning |
|------|---------|
| live | live mode enabled (currently `false`) |
| ct | counters/type (empty) |
| su | UI enabled |
| edit | edit mode |
| rb | rollback |
| ssd | server-side data |
| vw | viewport windowing |
| pick | picker enabled |
| conf | confirmations |
| fr | friends |
| prices | price config `{show,min,max}` (rubles; 55–250) |
| w1pub | wave-1 public (not present in sample) |
| wm | wall marks (not present in sample) |

---

## GET /api/cities

Searches available cities by name.

### Request

```
GET /api/cities?q=моск
```

Parameters

| Name | Type |
|------|------|
| q | string |

Response: `{"results":[{name,sub,lat,lon,zoom}]}`.

```json
{"results":[{"name":"Москва","sub":"Россия","lat":55.7558,"lon":37.6173,"zoom":13}]}
```

---

## GET /api/city/live

Live map statistics for a viewport: number of stations marked today, in 24h, the latest mark timestamp and the last few marks. Requires `lat` and `lon`.

### Request

```
GET /api/city/live?lat=55.75&lon=37.61
```

Parameters

| Name | Type |
|------|------|
| lat | float |
| lon | float |
| deg | float |

Missing `lat`/`lon` → **`422`** (`loc: ["query","lat"]` / `["query","lon"]`). Coordinates are rounded and a `deg` viewport span is appended via **`301` redirect** (`location: /api/city/live?lat=55.75&lon=37.60&deg=0.35`) — follow redirects.

### Response (observed)

```json
{"marked":840,"marks24":3934,"last_any":"2026-10-11 17:38:18","recent":[{"brand":"Лукойл","name":"Лукойл","at":"2026-10-11 17:38:18"}]}
```

| Field | Meaning |
|-------|---------|
| marked | stations marked today |
| marks24 | marks in the last 24h |
| last_any | timestamp of latest mark |
| recent | last marks `{brand,name,at}` |

---

## GET /api/eco/{osm_id}

Returns the eco-rating aggregate and recent marks for a station.

### Request

```
GET /api/eco/{osm_id}
```

### Response

```json
{"eco":{"c":5,"n":1,"t":"2026-10-06 03:15:01","h":{"5":1}},"marks":[{"c":5,"t":"2026-10-06 03:15:01","on_site":true}]}
```

`eco` is `null` and `marks` empty when the station has no eco data:

```json
{"eco":null,"marks":[]}
```

Fields

| Field | Meaning |
|-------|---------|
| eco.c | weighted eco score |
| eco.n | number of marks |
| eco.t | last mark timestamp |
| eco.h | score histogram `{score: count}` |
| marks[].c | individual mark score |
| marks[].on_site | marked on site |

### POST /api/eco (observed 2026-10-11)

Submit an eco mark. Body requires `cls` (eco class/score) — omitting it returns **`422`** (`loc:["body","cls"]`). With `cls` present but no valid `cvt`, returns **`403 {"detail":"cvt_required"}`**. Anonymous, no token → rejected before storage.

---

## GET /api/events

Returns an events feed. Accepts optional map-bound query parameters; returns an empty array when nothing matches.

### Request

```
GET /api/events
```

### Response

```json
[]
```

---

## GET /api/geoip

Returns approximate location based on IP.

### Request

```
GET /api/geoip
```

Response: `{code,lat,lon,city,launch,slug}`.

```json
{"code":"RU","lat":51.7157,"lon":39.1606,"city":"Воронеж","launch":false,"slug":"voronezh"}
```

Observed 2026-10-11: `200` with the same shape. The location is resolved from the requesting IP, so the returned city reflects the server/VPN egress, not any client-supplied coordinate. Anonymous, no token required; `launch` indicates a city-launch flag (here `false`).

---

## GET /api/reverse-city

Reverse geocoding (coords → city).

### Request

```
GET /api/reverse-city?lat=55.75&lon=37.61
```

Parameters

| Name | Type |
|------|------|
| lat | float |
| lon | float |

Response: `{city,slug}`.

```json
{"city":"Москва","slug":"moskva"}
```

Observed 2026-10-11: `200 {"city":"Москва","slug":"moskva"}` for `lat=55.75&lon=37.61`. Unrounded coordinates are accepted (no `301`).

---

## GET /api/search

Search stations by brand/name. Returns an **object** `{"stations":[...]}`.

### Request

```
GET /api/search?q=лукойл
```

Parameters

| Name | Type |
|------|------|
| q | string |

Per-station: `osm_id`, `brand`, `name`, `addr`, `lat`, `lon`, `distance_km` (null without origin), `status`. Note `osm_id` may be a **string** user-submitted id (`usr_...`) rather than a numeric OSM id.

### Origin parameters (observed 2026-10-11)

Supplying `lat` and `lon` fills `distance_km` and sorts results ascending by distance:

```
GET /api/search?q=лукойл&lat=55.75&lon=37.61
```

```json
{"stations":[{"osm_id":"365383468","brand":"Лукойл","name":"Лукойл","addr":"улица Коровий Вал, 9б","lat":55.7293559,"lon":37.617096,"distance_km":2.3,"status":"no"}]}
```

Without `lat`/`lon`, `distance_km` is `null` and results are unsorted.

> Non-ASCII `q` must be percent-encoded. A raw UTF-8 query string yields `400 Invalid HTTP request received` (uvicorn); use `curl -G --data-urlencode 'q=лукойл'`.

---

## GET /api/stations

Stations within a bounding box. Returns a **bare array** (not an object wrapper).

### Request

```
GET /api/stations?lat1=55.7&lon1=37.5&lat2=55.8&lon2=37.7
```

### Response

```json
[{"osm_id":"244205852","name":"Роснефть","brand":"Роснефть","lat":55.7012509,"lon":37.605104,"addr":"Загородное шоссе, 2Б","status":"yes","fuels_now":"92,95,95+,100,ДТ","dt_only":0,"conflict":null,"prices_now":{"100":{"p":100.7,"n":2,"t":"2026-10-11 02:11:30"},"92":{"p":69.1,"n":1,"t":"2026-10-11 02:11:30"},"95":{"p":74.9,"n":1,"t":"2026-10-11 17:29:52"}}}]
```

Per-station: `osm_id` (string), `name`, `brand`, `lat`, `lon`, `addr`, `status`, `fuels_now` (comma-joined string), `dt_only`, `conflict`, `prices_now` (map grade → `{p,n,t}`).

---

Loads stations inside map bounds. Returns a **flat JSON array** (not wrapped in an object).

### Example

```
GET /api/stations?lat1=55.75&lon1=37.60&lat2=55.80&lon2=37.65
GET /api/stations?lat1=55.75&lon1=37.60&lat2=55.80&lon2=37.65&detail=1
```

Parameters

| Name | Type |
|------|------|
| lat1 | float |
| lon1 | float |
| lat2 | float |
| lon2 | float |
| detail | flag | optional, `1` adds extended fields |

Observed response fields (per station)

| Field | Meaning |
|-------|---------|
| osm_id | OSM id or `usr_*` for user-added |
| name / brand | display name and brand |
| lat / lon | coordinates |
| addr | address |
| status | `yes` / `no` / `null` |
| fuels_now | present fuels, comma-separated (`92,95,95+,100,ДТ`) |
| dt_only | diesel-only flag |
| conflict | conflicting reports |
| prices_now | map of fuel → `{p,n,t}` (see below) |
| svc | service flag (e.g. `only`) |
| meta.f | fuels availability array (`dt`,`92`,`95`,`100`) |

`prices_now` entry shape: `{"p":<price>,"n":<confirmations>,"t":"<YYYY-MM-DD HH:MM:SS>"}`.
Fuel keys observed: `92`, `95`, `95+`, `98`, `100`, `ДТ`.

### Errors

- Requests with **more than 2 decimal places** in coordinates return `301 Moved Permanently` with a normalized `Location` (coordinates rounded to 2 decimals). Follow redirects.
- Served behind `ddos-guard`; sets `__ddg1_..__ddg10_` cookies and `x-cache: MISS-IPC`.

---

## GET /api/nearby

Returns nearby stations. Response is an **object** `{"stations":[...]}`, unlike `/api/stations`.

### Example

```
GET /api/nearby?lat=55.75&lon=37.70&radius_km=20
```

Parameters

| Name | Type |
|------|------|
| lat | float |
| lon | float |
| radius_km | float |

Observed response fields (per station)

| Field | Meaning |
|-------|---------|
| osm_id | OSM id or `usr_*` |
| brand / name | display name and brand |
| addr | address |
| lat / lon | coordinates |
| distance_km | distance from query point |
| status | `yes` / `no` / `null` |
| detail | human text, e.g. `"95, ДТ · Очередь до 15 мин"`, `"Заправка не работает"` |
| fuels_now | present fuels |
| confirmations | number of confirmations |
| last_at | last report timestamp |
| confidence_base | confidence score (0..1) |
| meta | object, e.g. `{"f":["dt","92","95"]}` (`f` = fuel types array) |

Top-level response fields: `stations` (array) and `updated` (server timestamp, `YYYY-MM-DD HH:MM:SS`).

### Notes

- `/api/nearby` is an **availability** endpoint and generally does **not** include `prices_now`.
- Coordinates must be given with at most 2 decimals, otherwise `301` redirect (rounded to 2 decimals).
- Follow redirects (`-L` in curl) or the empty body / `HTTP 301` is observed.

---

## GET /api/views

Returns station view statistics. Response is a **map** `osm_id → count`. With no known ids (or an unknown one) it returns an empty object `{}`.

Example

```
GET /api/views?ids=3811235156
```

Response

```json
{"3811235156":165891}
```

Notes (observed)

- `?osm_id=` / `?osm=` are ignored — the recognized parameter is `ids` (comma-separated). An unrecognized/empty id set yields `{}` with `200`.
- Counters are server-side per-station view totals, not per-visitor.

---

## GET /api/trust

Returns trust-related information.

Example

```
GET /api/trust
```

**Observed: `404 {"detail":"Not Found"}`** — endpoint not currently active/exposed.

Notes

- The `trust` value actually surfaced to the client comes from `GET /api/comments/{osm_id}` (per-station `confidenceBase`/`trust`-style fields) rather than a standalone endpoint.
- `/api/trust` may still return data when called with a valid session token; anonymous access is `404`.

---

## GET /api/share

Returns metadata used for sharing.

Example

```
GET /api/share?net=telegram
```

**Observed: `404 {"detail":"Not Found"}`** — not currently exposed (regardless of `net`).

---

## GET /api/share-snapshot

Returns image snapshot for sharing.

Example

```
GET /api/share-snapshot
```

**Observed: `404 {"detail":"Not Found"}`** — not currently exposed.

---

## GET /api/pwa

Returns Progressive Web App configuration.

Example

```
GET /api/pwa
```

**Observed: `404 {"detail":"Not Found"}`** — not currently exposed. The web manifest/service-worker config is served as static assets instead of this API route.

---

## POST /api/px

Pageview/impression beacon, fired once when a tracked element enters the viewport (IntersectionObserver threshold 0.5). Sent via `navigator.sendBeacon` (fallback: `POST` with `keepalive:true`).

Example body

```json
{
    "t":"gZKA2cBextyHguebu9YWRA",
    "v":"<viewport fingerprint>",
    "e":"<base36 timestamp + random nonce>"
}
```

Response: **`204 No Content`** (empty body).

## POST /api/views

Batched station view counters. Client accumulates per-`osm_id` counts in memory and flushes every 30 s via `sendBeacon`.

Example body

```json
{ "v": { "268902927": 3, "268902930": 1 } }
```

Response:

```json
{"ok":true}
```

## GET /api/events

SOS / user marks.

Example requests

```
GET /api/events?lat1=55.75&lon1=37.60&lat2=55.80&lon2=37.65&type=sos
GET /api/events?mine=sos
```

Responses (observed):

- bbox query → `[]` (array of events)
- `?mine=sos` → `{"items":[]}` (object wrapper)

## POST /api/events

Create / view / delete a mark. **Requires authorization** — an anonymous `sos` create returns `401 {"detail":"Unauthorized"}`.

Observed: anonymous create → `401`; `?mine=` GET uses the `items` wrapper.

Example bodies

```json
{ "type": "sos", "lat": 55.75, "lon": 37.61, "note": "..." }
{ "view": 9101 }
{ "del": 9101 }
```

---

## POST /api/price

Submit a fuel price for a station. Requires a valid `cvt` (card/visitor token) for the station. An anonymous request without `cvt` returns **`403 {"detail":"cvt_required"}`** before price-range checks.

### Request

```json
{
    "osm_id": "268902927",
    "fp": "<fingerprint>",
    "prices": {"95": 55.5, "92": 52.0},
    "vt": "<visitor token>",
    "cvt": "<card visitor token>"
}
```

`prices` keys are fuel grades (`92`, `95`, `95+`, `98`, `100`, `ДТ`); values are rubles per litre.

`osm_id` **must be a string** — sending it as a JSON number returns **`422`** (`loc:["body","osm_id"]`, `"Input should be a valid string"`) before any `cvt`/range check.

### Responses

| Code | Body | Meaning |
|------|------|---------|
| 200 | `{"price_rejected":[{"g":"95","lo":..,"hi":..}]}` | Accepted (empty array) or per-grade out-of-range rejections |
| 403 | `{"detail":"cvt_required"}` | Missing/invalid `cvt` (card not open) |
| 409 | | Price already confirmed today, or station not marked within 12h |

If `price_rejected` is non-empty, accepted grades are stored and rejected ones reported to the user.

---

## GET /api/ad/slot

Returns the current ad slot payload for the client.

### Response

```json
{"ad":null}
```

---

## POST /api/ad/event

Ad impression/click event beacon.

### Response

```json
{"ok":false}
```

---

## GET /api/rum

Real User Monitoring endpoint.

Example

```
GET /api/rum?fcp=1250
```

Observed metrics

- FCP
- Timing
- Navigation performance

**Observed: `404 {"detail":"Not Found"}`** — the `GET` form is not accepted. RUM is sent via **`POST /api/rum`** with a JSON metrics body; the server replies `{"ok":true}`.

### POST /api/rum (observed 2026-10-11)

```
POST /api/rum
Content-Type: application/json

{"fcp":1250,"ttfb":120,"dl":800}
```

Response: **`200 {"ok":true}`**. Anonymous, no token required.

### Request

```json
{"fcp":1250,"ttfb":120,"dl":800}
```

### Response

```json
{"ok":true}
```

---

## GET /api/thanks

Returns "thanks" information for a station.

Example

```
GET /api/thanks?osm_id=268902927
```

**Observed: `404 {"detail":"Not Found"}`** — endpoint not currently exposed.

---

## GET /api/thanks/mine

Returns current user's thank history.

Example

```
GET /api/thanks/mine?fp=visitor-id
```

### Response (observed)

```json
{"total":0,"scope":"device"}
```

`total` is the count of thanks; `scope:"device"` indicates the history is keyed to the device fingerprint, not an account. No `fp` param was required for the anonymous/device scope.

---

## GET /api/station-suggestions/mine

Returns suggestions submitted by current user.

Example

```
GET /api/station-suggestions/mine
```

---

## GET /api/comments/{osm_id}

Station detail with fuel status. Returns the `cvt` field used for voting.

### Request

```
GET /api/comments/{osm_id}?fp={fingerprint}
```

### Response (observed, full)

```json
{"status":"yes","confirmations":8,"svcFresh":true,"confirmationsFresh":4,"realCount":8,"svc":null,"updated":"2026-10-11 16:42:47","seeded":false,"views":201996,"fuelsNow":"","dtOnly":false,"pricesNow":{"95":{"p":74.79,"n":1,"t":"2026-10-09 05:01:23"}},"confidenceBase":0.9,"updatedSupport":"2026-10-11 12:42:53","freshConflict":null,"limited":false,"limits":null,"addr":"Олимпийский проспект 5с1, г. Москва","brand":"Лукойл","name":"Лукойл","lat":55.7838412,"lon":37.6228583,"eco":{"c":5,"n":2,"t":"2026-10-06 03:15:01","h":{"5":2}},"cvt":"afcbb2ec226df573a28b473a","myMark":null}
```

Additional fields beyond the summary: `svcFresh`, `confirmationsFresh`, `realCount`, `updated`, `seeded`, `views`, `fuelsNow`, `dtOnly`, `confidenceBase`, `updatedSupport`, `freshConflict`, `limited`, `limits`, `eco`.

### cvt token flow

The `cvt` (card visitor token) is a short-lived token bound to a specific station. The client stores it as `window._cvt = {osm, tok}` and:

- only reuses it when `_cvt.osm` matches the station being acted on;
- drops it when the response header `X-GB-Cached-At` indicates a cache older than **25 minutes** (`Date.now() - cachedAt <= 1500000`), or when the response was not cacheable (`var l = !i || c>0 && Date.now()-c<=15e5`);
- sends it as a **body field** `cvt` in `POST` requests (`/api/price`, `/api/eco`, `/api/comments-onsite`, `POST /api/comments`), and as a **query param** `cvt` in `GET /api/comments/{osm_id}/recent`.

---

## GET /api/comments/{osm_id}/recent

Recent votes for a station, newest first.

### Request

```
GET /api/comments/{osm_id}/recent?limit=12&fp={fingerprint}
```

### Response

```json
[{"status":"yes","detail":"92,95,ДТ","created_at":"2026-10-11 15:32:13","edited":false,"on_site":true,"svc":true}]
```

Fields: `status`, `detail`, `created_at`, `edited`, `on_site`, `svc`, `author_reliable`, `author_tier`, `acct_ok`.

---

## POST /api/comments

Submits a vote.

Content-Type

```
application/json
```

Example body

```json
{
    "osm_id":268902927,
    "name":"Газпромнефть",
    "lat":55.75,
    "lon":37.61,
    "status":"yes",
    "text":"AI-95, AI-92",
    "fp":"visitor-id",
    "cf":"turnstile-token",
    "vt":"visitor-token",
    "vlat":55.75,
    "vlon":37.61
}
```

Possible responses

| Code | Meaning |
|------|----------|
| 200 | Success |
| 403 | Region restricted |
| 409 | Duplicate vote |
| 429 | Rate limit |
| 422 | Validation error (missing required fields) |

### Full-cycle observation (2026-10-11)

With a freshly issued `vt` (from `GET /api/vt`), a valid `fp`, and all required fields, an anonymous vote was accepted:

```
POST /api/comments
{"osm_id":"268902927","name":"Лукойл","lat":55.7838412,"lon":37.6228583,"status":"yes","text":"95, ДТ","fp":"test123","vt":"<vt>","vlat":55.75,"vlon":37.61}
```

Response: **`200 {"ok":true,"edit_grace_left":3599}`**. `edit_grace_left` is seconds remaining to edit the just-submitted vote (~3600 s = 1 h). No `cf`/Turnstile token was required in this case.

### Validation

Required fields at schema level (FastAPI/Pydantic): `osm_id`, `name`, `lat`, `lon`, `status`, `text`.
A request missing them returns **`422`** (not `403`).

### Validation

A request that omits the required fields (`osm_id`, `name`, `lat`, `lon`, `status`, `text`) is rejected by FastAPI/Pydantic with **`422`** listing the missing `loc`s — e.g. a body with only `osm_id`/`status`/`detail`/`fp`/`vt`/`cvt` returns two errors for `lat` and `lon`. This happens before any auth/`cf`/`vt` check, so `422` ≠ authorization failure.

### Related comment endpoints

- `POST /api/comments-onsite` — body `{comment_id, osm_id, cvt}`. Requires authorization; anonymous call returns **`401 {"detail":"Unauthorized"}`**.
- `POST /api/comments-badges` — body `{items:["<osm_id>", ...]}` (array of **string** ids). Public. Response `{reliable:[], onsite:[], cos:{}, tiers:{}}`. Passing objects returns `500`.

  Observed populated response (badges auto-fetched with each comments request):

  ```json
  {"reliable":[6],"onsite":[],"cos":{"6":{"lvl":1,"streak":5,"color":"graphite","frame":"thin","badge":"1"}},"tiers":{"6":1}}
  ```

---

## POST /api/station-not-here

Reports that a station no longer exists.

Example

```json
{
    "osm_id":"268902927",
    "visitor_id":"fingerprint"
}
```

### Response (observed)

```json
{"ok":true,"reports":4,"queued":false}
```

`reports` is the running count of reports for the station; `queued` is `true` when the report was queued for review instead of applied immediately. Anonymous `fp` is sufficient.

---

## POST /api/station-suggestions

Submits a new station suggestion.

Example

```json
{
    "name":"Газпромнефть",
    "source_url":"https://yandex.ru/maps/...",
    "lat":55.75,
    "lon":37.61,
    "source_type":"map",
    "visitor_id":"fingerprint"
}
```

Possible responses

| Code | Meaning |
|------|----------|
| 200 | Accepted |
| 400 | Invalid request |
| 403 | Forbidden |
| 409 | Duplicate |
| 429 | Too many requests |
| 503 | Suggestions disabled |

### Validation (observed)

Schema requires `lat` and `lon`; a body without them returns **`422`** (`loc: ["body","lat"]`, `["body","lon"]`) before any duplicate/banned check.

### Response (observed)

```json
{"ok":true,"id":16669,"status":"pending","has_dup":false,"candidates":[]}
```

`id` is the assigned suggestion id, `status` is `pending` on acceptance, `has_dup` flags a detected duplicate, `candidates` lists near matches. Anonymous `fp`/`visitor_id` is sufficient (no `cf`/`vt` required at this stage).

---

## POST /api/station-suggestions/check

Checks a station before submission.

Example

```json
{
    "name":"Газпромнефть",
    "source_url":"https://yandex.ru/maps/...",
    "lat":55.75,
    "lon":37.61
}
```

Purpose

- Detect duplicates
- Detect pending requests
- Detect banned users

### Validation (observed)

Schema requires `lat` and `lon`; omitting them yields **`422`** with `loc: ["body","lat"]` / `["body","lon"]`. Note `map_url` is **not** a recognized field — the check expects coordinates (the URL is resolved separately via `/resolve`).

With `lat`/`lon` present and a dummy `fp`:

```json
{"candidates":[],"has_hard":false,"has_block":false,"has_pending":false,"pending":[],"banned":false,"excluded_point":null}
```

Anonymous (no `vt`/`cf`) — only `fp` is required.

---

## POST /api/station-suggestions/resolve

Public endpoint that resolves a map link (Yandex Maps / 2GIS) into geographic coordinates. Used by the station-suggestion UI so the user can paste a map URL instead of entering coordinates manually.

### Request

```http
POST /api/station-suggestions/resolve
Content-Type: application/json

{"url":"https://yandex.ru/maps/213/moscow/?ll=37.6%2C55.7"}
```

The `url` field is required. Accepted hosts: `yandex.ru/maps`, `2gis.ru`. Other hosts (e.g. `openstreetmap.org`, `gdebenz.ru`) return **`400 {"detail":"bad_url"}`**.

### Resolution behavior

Coordinates are parsed from the URL parameters.

| URL pattern | Result | `approx` |
|-------------|--------|----------|
| `yandex.ru/maps/?pt=lon,lat` | `lat`,`lon` from `pt` | `false` |
| `yandex.ru/maps/<...>?ll=lon%2Clat` | `lat`,`lon` from `ll` (map viewport center) | `true` |
| `yandex.ru/maps/-/<short-id>` | resolves the short link server-side | `true` |
| `2gis.ru/...?m=lon%2Clat%2Fzoom` | `lat`,`lon` from `m` | `true` |

`approx` is `true` when only a viewport/center coordinate is available (not a precise point), and `false` when the URL carries an exact point (`pt`).

### Authentication

Anonymous — the `fp` / `vt` / `rt` token set is sufficient. No moderator token required.

### Response

```json
{"ok": true, "lat": 55.7, "lon": 37.6, "approx": true}
```

`ok` is `false` when a recognized host is given but no coordinates can be extracted:

```json
{"ok": false}
```

### Notes

- Despite being described as "internal" in earlier revisions, the endpoint is publicly reachable and validates only the URL host.
- Observed 2026-10-11 against `https://gdebenz.ru`.

---

## Common Response Codes

| Code | Description |
|------|-------------|
| 200 | Success |
| 400 | Invalid request |
| 401 | Unauthorized (observed: `/api/friends`, `/api/events` POST, `/api/comments-onsite`) |
| 403 | Forbidden |
| 404 | Not found |
| 409 | Conflict |
| 429 | Too many requests |
| 500 | Internal Server Error |
| 503 | Service unavailable |

---

## Authentication Requirements

| Endpoint | VT | RT | Fingerprint | Turnstile |
|----------|----|----|-------------|------------|
| /api/vt | No | No | No | No |
| /api/rt | No | No | No | No |
| /api/comments | Yes | No | Yes | Optional |
| /api/station-not-here | No | Yes | Yes | No |
| /api/station-suggestions | No | No | Yes | No |
| /api/station-suggestions/check | No | No | Yes | No |

---

## Notes

- All endpoints use HTTPS.
- JSON is used for all request and response bodies.
- Authentication is token-based rather than session-based.
- Tokens are refreshed automatically by the client.
- Some endpoints require browser fingerprint verification.
- Additional server-side validation may exist but cannot be observed from the public client.
