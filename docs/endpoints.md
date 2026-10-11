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
| POST | /api/eco | Submit eco/parking report `{osm_id,cls,fp,vt,...}` |
| POST | /api/eco/undo | Undo own eco mark `{osm_id,fp}` |
| GET | /api/eco/{osm_id} | Eco state for station |
| GET | /api/friends | Friends list / status (`?`+q, 404 = off) |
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
    "vt":"2f8819c09b094bb48d4aa407",
    "ttl":1800
}
```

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
    "rt":"06b2295cbf9d79b7ed51490e"
}
```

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

Observed fields

| Field | Meaning |
|------|---------|
| live | live mode enabled |
| ct | counters/type |
| su | UI enabled |
| edit | edit mode |
| ssd | server-side data |
| vw | viewport windowing |
| conf | confirmations |
| w1pub | wave-1 public |
| prices | price config |
| wm | wall marks |
| fr | friends |
| pick | picker enabled |
| rb | rollback |

---

## GET /api/cities

Searches available cities.

### Request

```
GET /api/cities?q=moscow
```

Parameters

| Name | Type |
|------|------|
| q | string |

---

## GET /api/city/live

Returns live statistics for a city.

### Request

```
GET /api/city/live?lat=55.75&lon=37.61
```

Parameters

| Name | Type |
|------|------|
| lat | float |
| lon | float |

---

## GET /api/geoip

Returns approximate location based on IP.

### Request

```
GET /api/geoip
```

---

## GET /api/reverse-city

Reverse geocoding.

### Request

```
GET /api/reverse-city?lat=55.75&lon=37.61
```

Parameters

| Name | Type |
|------|------|
| lat | float |
| lon | float |

---

## GET /api/search

Search stations.

### Request

```
GET /api/search?q=lukoil
```

Parameters

| Name | Type |
|------|------|
| q | string |

---

## GET /api/stations

Loads stations inside map bounds.

### Example

```
GET /api/stations?lat1=55.75&lon1=37.60&lat2=55.80&lon2=37.65
```

Parameters

| Name | Type |
|------|------|
| lat1 | float |
| lon1 | float |
| lat2 | float |
| lon2 | float |

---

## GET /api/nearby

Returns nearby stations.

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

---

## GET /api/views

Returns station view statistics.

Example

```
GET /api/views?ids=268902927
```

---

## GET /api/trust

Returns trust-related information.

Example

```
GET /api/trust
```

---

## GET /api/share

Returns metadata used for sharing.

Example

```
GET /api/share?net=telegram
```

---

## GET /api/share-snapshot

Returns image snapshot for sharing.

Example

```
GET /api/share-snapshot
```

---

## GET /api/pwa

Returns Progressive Web App configuration.

Example

```
GET /api/pwa
```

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

## POST /api/views

Batched station view counters. Client accumulates per-`osm_id` counts in memory and flushes every 30 s via `sendBeacon`.

Example body

```json
{ "v": { "268902927": 3, "268902930": 1 } }
```

## GET /api/events

SOS / user marks.

Example requests

```
GET /api/events?lat1=55.75&lon1=37.60&lat2=55.80&lon2=37.65&type=sos
GET /api/events?mine=sos
```

## POST /api/events

Create / view / delete a mark.

Example bodies

```json
{ "type": "sos", "lat": 55.75, "lon": 37.61, "note": "..." }
{ "view": 9101 }
{ "del": 9101 }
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

---

## GET /api/thanks

Returns "thanks" information for a station.

Example

```
GET /api/thanks?osm_id=268902927
```

---

## GET /api/thanks/mine

Returns current user's thank history.

Example

```
GET /api/thanks/mine?fp=visitor-id
```

---

## GET /api/station-suggestions/mine

Returns suggestions submitted by current user.

Example

```
GET /api/station-suggestions/mine
```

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

---

## POST /api/station-suggestions/resolve

Internal / moderator endpoint used to resolve a pending station suggestion.

### Request

```http
POST /api/station-suggestions/resolve
```

Referenced in the client bundle, but no user-facing UI flow was observed invoking it during normal operation.

### Request Body

Not observed in traffic.

Based on the surrounding suggestion layer, it most likely carries a suggestion identifier and a resolution decision (accept / reject), possibly alongside a moderator token.

### Authentication

Unknown.

If it is a moderator-only endpoint it likely requires a privileged token rather than the anonymous `fp` / `vt` / `rt` set used by public mutation endpoints.

### Response

Not observed.

### Notes

- Marked as an internal endpoint in the client code.
- Server behavior cannot be determined from public client-side inspection alone.
- Listed here for completeness of the discovered endpoint surface.

---

## Common Response Codes

| Code | Description |
|------|-------------|
| 200 | Success |
| 400 | Invalid request |
| 401 | Unauthorized (not observed) |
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
