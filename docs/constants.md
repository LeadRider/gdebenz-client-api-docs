# Constants

This document describes constants, configuration values, enumerations, and runtime limits used by the GdeBenz web client.

---

## Status Types

The client defines four primary station status values.

| Status | Description |
|----------|-------------|
| yes | Fuel available |
| queue | Queue at station |
| low | Limited fuel |
| no | No fuel |

---

### Status Object

```javascript
ST = {

    yes: {
        l: "Есть топливо",
        c: "#22C55E",
        t: "#4ADE80"
    },

    queue: {
        l: "Очередь",
        c: "#F97316",
        t: "#FB923C"
    },

    low: {
        l: "Мало топлива",
        c: "#FACC15",
        t: "#FACC15"
    },

    no: {
        l: "Нет топлива",
        c: "#EF4444",
        t: "#F87171"
    }

}
```

---

## Fuel Grades

The client supports multiple fuel grades.

Example:

```javascript
FUEL_GRADES = [

    "92",

    "95",

    "98",

    "100",

    "ДТ",

    "Газ"

]
```

---

## Vote Cooldown

```
4 hours
```

Milliseconds

```javascript
14400000
```

---

## Visitor Token Lifetime

```
1800 seconds
```

```
30 minutes
```

Returned by

```
GET /api/vt
```

Example

```json
{
    "vt":"2f8819c09b094bb48d4aa407",
    "ttl":1800
}
```

---

## VT Refresh Interval

```javascript
900000 ms
```

```
15 minutes
```

Implementation

```javascript
setInterval(vtRefresh,900000)
```

---

## RT Refresh Interval

```javascript
600000 ms
```

```
10 minutes
```

Implementation

```javascript
setInterval(rtRefresh,600000)
```

---

## Nearby Radius

Default nearby search radius

```
20 km
```

Example

```
/api/nearby?radius_km=20
```

---

## Nearby Vote Distance

Votes are considered "on-site" if

```
<= 300 meters
```

Source

```javascript
distance_km <= 0.3
```

---

## Minimum Map Zoom

```javascript
MIN_ZOOM = 9
```

---

## Default Map Center

```javascript
MOSCOW = [

    55.7558,

    37.6173

]
```

---

## Token Names

### Visitor Token

```
__VT
```

---

### Report Token

```
__RT
```

---

### Comment Token

```
_cvt
```

---

### Cloudflare Token

```
_cfToken
```

---

## Local Storage Keys

| Key | Description |
|------|-------------|
| gas_cid | Browser identifier |
| gas_votes | Vote cache |
| gas_votes_t | Vote timestamps |
| gas_theme | Theme |
| geo_primed | Geolocation initialized |

---

## Browser Events

VT refresh

```javascript
visibilitychange
```

---

RT refresh

```javascript
visibilitychange
```

---

Geo refresh

```javascript
visibilitychange
```

---

## Browser Fingerprint

Hash algorithm

```
SHA-256
```

Generated from

- Canvas
- Screen resolution
- Platform
- Hardware concurrency
- Browser language
- Time zone

Result length

```
32 hexadecimal characters
```

---

## Supported Themes

```
light
dark
```

Stored as

```
gas_theme
```

---

## Supported HTTP Methods

```
GET
POST
```

---

## Supported Content Type

```
application/json
```

---

## Default Request Headers

```http
Content-Type: application/json
```

---

Report requests

```http
X-RT: <report token>
```

---

## Supported Map Providers

Leaflet

```
leaflet.js
```

Leaflet MarkerCluster

```
leaflet.markercluster.js
```

Esri Vector Tiles

```
World_Basemap
```

PMTiles

```
russia.pmtiles
```

---

## External Services

Yandex Metrica

```
mc.yandex.ru
```

---

Cloudflare Turnstile

```
_cfToken
```

---

Yandex Maps

```
https://yandex.ru/maps/
```

---

2GIS

```
https://2gis.ru/
```

---

Telegram

```
https://t.me/share/url
```

---

VK

```
https://vk.com/share.php
```

---

MAX

```
https://max.ru/
```

---

## Runtime Constants

Vote timeout

```
2200 ms
```

---

Vote success dialog

```
2800 ms
```

---

Vote success dialog (high impact)

```
3400 ms
```

---

Backup hint delay

```
5000 ms
```

---

Share dialog delay

```
6000 ms
```

---

Geo refresh timeout

```
300 ms
```

---

## HTTP Status Codes

| Code | Meaning |
|-------|----------|
| 200 | Success |
| 400 | Invalid request |
| 403 | Forbidden |
| 404 | Not found |
| 409 | Conflict |
| 429 | Rate limited |
| 500 | Internal server error |
| 503 | Service unavailable |

---

## Demo Mode

```javascript
DEMO
```

Boolean.

When enabled, votes are simulated locally.

---

## Smart Pick

```javascript
PICK_V2
```

Enables Smart Pick functionality.

---

## Status Labels

| Value | UI Label |
|---------|----------|
| yes | Есть топливо |
| queue | Очередь |
| low | Мало топлива |
| no | Нет топлива |

---

## Default Colors

| Status | Color |
|---------|---------|
| yes | #22C55E |
| queue | #F97316 |
| low | #FACC15 |
| no | #EF4444 |

---

## Default Endpoints

| Endpoint | Purpose |
|-----------|----------|
| /api/vt | Visitor Token |
| /api/rt | Report Token |
| /api/comments | Submit vote |
| /api/nearby | Nearby stations |
| /api/search | Search |
| /api/views | View counters |
| /api/trust | Trust information |
| /api/cfg | Client configuration |

---

## Runtime Limits

| Parameter | Value |
|------------|-------|
| Vote cooldown | 4 hours |
| VT lifetime | 30 minutes |
| VT refresh | 15 minutes |
| RT refresh | 10 minutes |
| Nearby radius | 20 km |
| Nearby vote distance | 300 m |
| Minimum zoom | 9 |
| Fingerprint hash | SHA-256 |
| Fingerprint length | 32 characters |

---

## Summary

The GdeBenz client relies on a small set of constants that define:

- Station statuses
- Fuel grades
- Runtime timers
- Token lifetimes
- Browser storage keys
- API defaults
- HTTP behavior
- UI colors
- Mapping configuration
- Client-side runtime limits
