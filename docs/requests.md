# HTTP Requests

> Reverse-engineered HTTP requests used by the gdebenz.ru frontend.

This document describes all currently known HTTP requests performed by the public web client.

---

## Base URL

```
https://gdebenz.ru
```

API Base

```
https://gdebenz.ru/api/
```

---

## Request Headers

Most GET requests require no custom headers.

Typical browser request:

```http
GET /api/nearby HTTP/2

Accept: application/json
Accept-Language: en-US,en;q=0.9
Origin: https://gdebenz.ru
Referer: https://gdebenz.ru/
User-Agent: Mozilla/5.0
```

Some requests additionally include:

```http
X-RT: <request-token>
```

---

## Content Types

GET

```
application/json
```

POST

```
Content-Type: application/json
```

---

## GET Requests

---

### Configuration

```http
GET /api/cfg
```

Purpose

Returns frontend configuration.

---

### Vote Token

```http
GET /api/vt
```

Response

```json
{
    "vt":"2f8819c09b094bb48d4aa407",
    "ttl":1800
}
```

---

### Request Token

```http
GET /api/rt
```

Response

```json
{
    "rt":"06b2295cbf9d79b7ed51490e",
    "ttl":1800
}
```

---

### Nearby Stations

```http
GET /api/nearby
```

Parameters

| Name | Type |
|------|------|
| lat | float |
| lon | float |
| radius_km | integer |

Example

```http
GET /api/nearby?lat=55.75&lon=37.70&radius_km=20
```

---

### Stations

```http
GET /api/stations
```

Bounding box

```http
GET /api/stations?lat1=55.75&lon1=37.60&lat2=55.80&lon2=37.65
```

---

### Search

```http
GET /api/search
```

Example

```http
GET /api/search?q=Лукойл
```

---

### Cities

```http
GET /api/cities
```

---

### Live City

```http
GET /api/city/live
```

or

```http
GET /api/city/live?lat=55.75&lon=37.61
```

---

### Reverse City

```http
GET /api/reverse-city
```

Example

```http
GET /api/reverse-city?lat=55.75&lon=37.61
```

---

### GeoIP

```http
GET /api/geoip
```

---

### Views

```http
GET /api/views
```

Example

```http
GET /api/views?ids=268902927,123456789
```

---

### Thanks

```http
GET /api/thanks
```

Example

```http
GET /api/thanks?osm_id=268902927
```

---

### My Thanks

```http
GET /api/thanks/mine
```

Example

```http
GET /api/thanks/mine?fp=<fingerprint>
```

---

### Share

```http
GET /api/share
```

---

### Share Snapshot

```http
GET /api/share-snapshot
```

---

### Trust

```http
GET /api/trust
```

---

### PWA

```http
GET /api/pwa
```

---

### Analytics

```http
GET /api/rum
```

Example

```http
GET /api/rum?fcp=1240
```

---

### PX

```http
GET /api/px
```

---

### My Suggestions

```http
GET /api/station-suggestions/mine
```

---

## POST Requests

---

### Submit Vote

```http
POST /api/comments
```

Headers

```http
Content-Type: application/json
```

Example

```json
{
    "osm_id":"268902927",
    "name":"Газпромнефть",
    "lat":55.75,
    "lon":37.61,
    "status":"yes",
    "text":"",
    "fp":"xxxxxxxx",
    "cf":"",
    "vt":"xxxxxxxx",
    "cvt":"xxxxxxxx",
    "vlat":55.75,
    "vlon":37.61
}
```

---

### Report Comment

```http
POST /api/comments/{osm_id}/report
```

No request body.

---

### Station Not Here

```http
POST /api/station-not-here
```

Example

```json
{
    "osm_id":"268902927",
    "visitor_id":"xxxxxxxx"
}
```

---

### Station Suggestion

```http
POST /api/station-suggestions
```

Example

```json
{
    "name":"Газпромнефть",
    "source_url":"https://yandex.ru/maps/...",
    "lat":55.75,
    "lon":37.61,
    "source_type":"map",
    "visitor_id":"xxxxxxxx"
}
```

---

### Suggestion Check

```http
POST /api/station-suggestions/check
```

Uses the same payload as the suggestion endpoint.

---

### Suggestion Resolve

```http
POST /api/station-suggestions/resolve
Content-Type: application/json

{"url":"https://yandex.ru/maps/213/moscow/?ll=37.6%2C55.7"}
```

Public endpoint that resolves a Yandex Maps / 2GIS link into coordinates. Returns `{"ok":true,"lat":..,"lon":..,"approx":bool}`, or `{"ok":false}` when a recognized host yields no coordinates. Unrecognized hosts return `400 {"detail":"bad_url"}`.

See [Endpoints](endpoints.md#post-apistation-suggestionsresolve) for details.

---

## HTTP Status Codes

### 200

Successful request.

---

### 400

Bad request.

Usually invalid JSON or parameters.

---

### 403

Forbidden.

Observed message

```
Available only from Russia.
```

---

### 409

Conflict.

Observed reasons

- duplicate vote
- vote cooldown

---

### 429

Too many requests.

Observed message

```
Too many requests.
Try again later.
```

---

### 503

Service temporarily disabled.

Observed on suggestion submission.

---

## Request Parameters

### Geographic

| Parameter | Description |
|------------|-------------|
| lat | Latitude |
| lon | Longitude |
| lat1 | Bounding box latitude |
| lon1 | Bounding box longitude |
| lat2 | Bounding box latitude |
| lon2 | Bounding box longitude |
| radius_km | Search radius |

---

### Voting

| Parameter | Description |
|------------|-------------|
| osm_id | OpenStreetMap object id |
| status | Vote status |
| text | Optional comment |
| vt | Vote token |
| fp | Fingerprint |
| cvt | Comment verification token |
| cf | Turnstile token |
| vlat | Visitor latitude |
| vlon | Visitor longitude |

---

### Search

| Parameter | Description |
|------------|-------------|
| q | Search query |

---

### Share

Known parameter

```
net
```

---

## Request Flow

```
Client

    │

    ├── GET /api/vt

    │

    ├── GET /api/rt

    │

    ├── GET /api/cfg

    │

    ├── GET /api/nearby

    │

    ├── GET /api/views

    │

    └── POST /api/comments
```

---

## Observed Request Frequency

| Endpoint | Frequency |
|------------|----------|
| /api/vt | Every 15 minutes |
| /api/rt | Every 10 minutes |
| /api/views | On map update |
| /api/nearby | On map movement |
| /api/city/live | On city page |
| /api/search | User initiated |

---

## Notes

This document reflects the behavior of the current public frontend.

Endpoints, request formats, and validation logic may change without notice.
