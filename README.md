# GdeBenz Client API Documentation

> **Reverse-engineered client-side API documentation for https://gdebenz.ru**

This repository documents the **public client-side JavaScript API** used by the GdeBenz web application.

The documentation is based entirely on analysis of the frontend bundle (`vendor/app.*.js`), browser DevTools, and publicly accessible endpoints.

---

# Disclaimer

This project is **not affiliated with GdeBenz**.

Everything described here was obtained from publicly available client-side code and publicly accessible HTTP requests.

No private server code or confidential information was used.

---

# Overview

The frontend communicates with the backend exclusively through REST endpoints under:

```
/api/*
```

The application periodically requests short-lived tokens, downloads nearby stations, submits user reports, retrieves statistics, and updates map information.

---

# Authentication

The client does **not** use traditional user authentication.

Instead it relies on several anonymous identifiers.

## Visitor Fingerprint

Generated locally:

```javascript
getFingerprint()
```

Stored in:

```
localStorage
gas_cid
```

Used as:

```json
{
  "fp": "xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
}
```

---

## VT Token

Endpoint:

```
GET /api/vt
```

Response:

```json
{
  "vt":"xxxxxxxxxxxxxxxx",
  "ttl":1800
}
```

Automatically refreshed every 15 minutes.

Used inside vote requests.

---

## RT Token

Endpoint:

```
GET /api/rt
```

Response:

```json
{
    "rt":"xxxxxxxxxxxxxxxx"
}
```

Used in request headers:

```
X-RT: <token>
```

Automatically refreshed every 10 minutes.

---

## Cloudflare Turnstile

Vote requests include

```json
cf
```

which contains the Turnstile token when enabled.

---

## CVT Token

Optional token.

Stored as

```javascript
window._cvt
```

Example

```json
{
    "osm":"1256947521",
    "tok":"9d55291b963..."
}
```

Added only for selected stations.

---

# Main API

---

## GET /api/nearby

Returns nearby gas stations.

Parameters

| Parameter | Description |
|------------|-------------|
| lat | Latitude |
| lon | Longitude |
| radius_km | Search radius |

Example

```
GET /api/nearby?lat=55.75&lon=37.61&radius_km=20
```

---

## GET /api/search

Search stations.

Example

```
GET /api/search?q=лукойл
```

---

## GET /api/stations

Downloads stations inside current viewport.

---

## GET /api/views

Returns view statistics.

---

## GET /api/trust

Returns trust information.

---

## GET /api/cfg

Downloads runtime configuration.

---

## GET /api/cities

Returns city list.

---

## GET /api/city/live

Returns live city statistics.

Parameters:

```
lat
lon
```

---

## GET /api/geoip

Approximate user location.

---

## GET /api/reverse-city

Reverse geocoding.

---

## GET /api/share

Creates share data.

---

## GET /api/share-snapshot

Returns image snapshot.

---

## GET /api/pwa

PWA configuration.

---

## GET /api/px

Pixel endpoint.

---

## GET /api/rum

Real User Metrics.

---

# Voting

Endpoint

```
POST /api/comments
```

Content-Type

```
application/json
```

Example payload

```json
{
  "osm_id":"123456789",
  "name":"Lukoil",
  "lat":55.75,
  "lon":37.61,
  "status":"yes",
  "text":"",
  "fp":"fingerprint",
  "cf":"turnstile",
  "vt":"token",
  "cvt":"optional"
}
```

Possible statuses

| Value | Meaning |
|---------|----------|
| yes | Fuel available |
| queue | Queue |
| low | Low fuel |
| no | No fuel |

---

## Vote Responses

### 200

Vote accepted.

---

### 403

Region restricted.

Frontend message

```
Available only from Russia.
```

---

### 409

Duplicate vote.

Possible reason

```
revote_cooldown
```

---

### 429

Too many requests.

---

# Report Station

```
POST /api/comments/{osm_id}/report
```

Reports incorrect information.

---

# Station Does Not Exist

```
POST /api/station-not-here
```

Payload

```json
{
    "osm_id":"123456",
    "visitor_id":"fingerprint"
}
```

---

# Station Suggestions

---

## POST /api/station-suggestions

Submit new station.

---

## POST /api/station-suggestions/check

Duplicate detection.

---

## GET /api/station-suggestions/mine

Returns user's suggestions.

---

## POST /api/station-suggestions/resolve

Resolve station coordinates.

---

# Thanks API

```
GET /api/thanks
```

```
GET /api/thanks/mine
```

---

# Share API

```
GET /api/share
```

```
GET /api/share-snapshot
```

---

# Runtime Tokens

## VT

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

## RT

```
GET /api/rt
```

Header helper

```javascript
{
    "X-RT": window.__RT
}
```

---

# Frontend Functions

## submitComment()

Submits user vote.

---

## reportStation()

Reports incorrect station.

---

## reportNotHere()

Reports missing station.

---

## sgSubmit()

Submits station suggestion.

---

## vtRefresh()

Refreshes VT token.

---

## rtRefresh()

Refreshes RT token.

---

## getFingerprint()

Generates persistent visitor fingerprint.

---

## loadNearby()

Downloads nearby stations.

---

## renderStatusBlock()

Renders station status UI.

---

## selectStatus()

Selects vote status.

---

## showVoteThanks()

Displays success popup.

---

# Local Storage

| Key | Purpose |
|------|----------|
| gas_cid | Visitor fingerprint |
| gas_votes | User votes |
| gas_votes_t | Vote timestamps |
| gas_theme | UI theme |
| gas_impact | User impact score |

---

# HTTP Status Codes

| Code | Meaning |
|--------|---------|
| 200 | Success |
| 400 | Invalid request |
| 403 | Region blocked |
| 409 | Duplicate vote |
| 429 | Rate limited |
| 503 | Service unavailable |

---

# Technologies

- Vanilla JavaScript
- Leaflet
- Leaflet MarkerCluster
- Cloudflare Turnstile
- Yandex Metrica
- PWA
- Service Worker
- Canvas Fingerprinting
- Crypto API (SHA-256)

---

# Notes

This documentation covers the **client-side API** only.

Internal backend logic, database models, moderation workflow, scoring algorithms, and validation mechanisms are not part of this documentation because they are implemented server-side.

---

# License

MIT
