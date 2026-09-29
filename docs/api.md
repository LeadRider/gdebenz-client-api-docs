# Client API Documentation

> **Status:** Reverse engineered from the public frontend.
>
> This documentation describes the client-side HTTP API currently used by the gdebenz.ru web application. It is based exclusively on publicly accessible JavaScript code and observed network requests.

---

## Base URL

```
https://gdebenz.ru
```

All API endpoints are relative to:

```
https://gdebenz.ru/api/
```

---

## Authentication

The public API does **not** require authentication for most GET requests.

Some POST requests require temporary validation tokens.

### VT Token

```
GET /api/vt
```

Response:

```json
{
    "vt": "2f8819c09b094bb48d4aa407",
    "ttl": 1800
}
```

Fields:

| Field | Description |
|--------|-------------|
| vt | Temporary vote token |
| ttl | Lifetime (seconds) |

---

### RT Token

```
GET /api/rt
```

Response:

```json
{
    "rt": "06b2295cbf9d79b7ed51490e",
    "ttl": 1800
}
```

Used in request header:

```
X-RT: <token>
```

---

## Device Fingerprint

The frontend generates a visitor fingerprint.

Generation uses:

- localStorage
- Canvas fingerprint
- SHA-256
- navigator.platform
- hardwareConcurrency
- language
- screen resolution
- timezone

Example:

```
gas_cid
```

Stored inside LocalStorage.

---

## API Endpoints

---

### Configuration

```
GET /api/cfg
```

Returns frontend configuration.

---

### Cities

```
GET /api/cities
```

Returns supported cities.

---

### Live City Information

```
GET /api/city/live
```

or

```
GET /api/city/live?lat=<lat>&lon=<lon>
```

Returns statistics used on city pages.

---

### Nearby Stations

```
GET /api/nearby
```

Parameters

| Name | Type |
|------|------|
| lat | float |
| lon | float |
| radius_km | int |

Example

```
GET /api/nearby?lat=55.75&lon=37.70&radius_km=20
```

Returns nearby stations.

---

### Search

```
GET /api/search
```

Example

```
GET /api/search?q=Лукойл
```

---

### Reverse City

```
GET /api/reverse-city
```

Example

```
GET /api/reverse-city?lat=55.75&lon=37.61
```

---

### GeoIP

```
GET /api/geoip
```

Returns approximate user location.

---

### Stations

```
GET /api/stations
```

Bounding box example

```
GET /api/stations?lat1=55.75&lon1=37.60&lat2=55.80&lon2=37.65
```

---

## Comments

### Create Comment

```
POST /api/comments
```

Body

```json
{
    "osm_id": "...",
    "name": "...",
    "lat": 55.75,
    "lon": 37.61,
    "status": "yes",
    "text": "...",
    "fp": "...",
    "cf": "...",
    "vt": "...",
    "cvt": "...",
    "vlat": 55.75,
    "vlon": 37.61
}
```

Known status values

```
yes
queue
low
no
```

---

### Report Comment

```
POST /api/comments/{osm_id}/report
```

Reports incorrect information.

---

## Station Not Here

```
POST /api/station-not-here
```

Body

```json
{
    "osm_id":"123456",
    "visitor_id":"..."
}
```

---

## Station Suggestions

### Create

```
POST /api/station-suggestions
```

Body

```json
{
    "name":"...",
    "source_url":"...",
    "lat":55.75,
    "lon":37.61,
    "source_type":"map",
    "visitor_id":"..."
}
```

---

### Check

```
POST /api/station-suggestions/check
```

Checks duplicates before submission.

---

### Mine

```
GET /api/station-suggestions/mine
```

---

### Resolve

```
POST /api/station-suggestions/resolve
```

---

## Thanks

```
GET /api/thanks
```

Example

```
GET /api/thanks?osm_id=123
```

---

### My Thanks

```
GET /api/thanks/mine
```

Example

```
GET /api/thanks/mine?fp=<fingerprint>
```

---

## Views

```
GET /api/views
```

Example

```
GET /api/views?ids=123,456
```

---

## Trust

```
GET /api/trust
```

Returns trust-related information used by the frontend.

---

## Share

```
GET /api/share
```

---

### Share Snapshot

```
GET /api/share-snapshot
```

Used for social sharing.

---

## PWA

```
GET /api/pwa
```

Returns Progressive Web App configuration.

---

## Analytics

### RUM

```
GET /api/rum
```

Example

```
GET /api/rum?fcp=...
```

Real User Monitoring.

---

### PX

```
GET /api/px
```

Internal analytics endpoint.

---

## Rate Limits

Observed HTTP responses

| Status | Meaning |
|---------|----------|
|200|OK|
|400|Bad Request|
|403|Forbidden|
|409|Duplicate / Cooldown|
|429|Rate Limited|
|503|Temporarily Disabled|

---

## Vote Status Values

| Value | Description |
|--------|-------------|
| yes | Fuel available |
| queue | Queue |
| low | Low fuel |
| no | No fuel |

---

## Frontend Tokens

| Token | Purpose |
|--------|----------|
| VT | Vote token |
| RT | Request token |
| CVT | Comment verification token |
| FP | Visitor fingerprint |
| CF | Cloudflare Turnstile token |

---

## Local Storage Keys

Observed keys

```
gas_votes
gas_votes_t
gas_cid
gas_theme
geo_primed
```

---

## JavaScript Functions

Observed client functions

```
submitComment()
reportStation()
reportNotHere()
selectStatus()
vtRefresh()
rtRefresh()
getFingerprint()
showVoteThanks()
loadStationInfo()
renderStatusBlock()
buildFuelV2HTML()
sgSubmit()
```

---

## Security

Observed protections

- VT temporary tokens
- RT request tokens
- Cloudflare Turnstile
- Device fingerprinting
- Vote cooldown
- Rate limiting
- Geo verification
- Origin validation

---

## Disclaimer

This repository is **not affiliated with gdebenz.ru**.

All information contained in this document was obtained exclusively through analysis of publicly available JavaScript code, HTTP requests, and browser developer tools.

No proprietary server-side source code or confidential information is included.
