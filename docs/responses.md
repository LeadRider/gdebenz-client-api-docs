# Responses

> Reverse-engineered HTTP responses returned by the public gdebenz.ru client API.

This document describes the currently known response formats observed while interacting with the public frontend.

---

## Response Format

Most endpoints return JSON.

Example:

```json
{
    "success": true
}
```

or

```json
{
    "data": {}
}
```

Some endpoints return plain arrays.

---

## HTTP Status Codes

| Code | Meaning |
|------|---------|
| 200 | Success |
| 400 | Invalid request |
| 403 | Forbidden |
| 404 | Not found |
| 409 | Conflict |
| 429 | Too many requests |
| 500 | Internal Server Error |
| 503 | Service unavailable |

---

## GET /api/vt

Status

```
200 OK
```

Example

```json
{
    "vt": "2f8819c09b094bb48d4aa407",
    "ttl": 1800
}
```

Fields

| Field | Type | Description |
|------|------|-------------|
| vt | string | Vote token |
| ttl | integer | Lifetime in seconds |

---

## GET /api/rt

Status

```
200 OK
```

Example

```json
{
    "rt": "06b2295cbf9d79b7ed51490e",
    "ttl": 1800
}
```

Fields

| Field | Type |
|------|------|
| rt | string |
| ttl | integer |

---

## GET /api/nearby

Status

```
200 OK
```

Returns

```json
[
    {
        "osm_id": 268902927,
        "name": "Газпромнефть",
        "brand": "Газпромнефть",
        "lat": 55.755,
        "lon": 37.618,
        "status": "yes",
        "distance_km": 1.8
    }
]
```

Observed fields

| Field | Type |
|------|------|
| osm_id | integer |
| name | string |
| brand | string |
| lat | number |
| lon | number |
| distance_km | number |
| status | string |
| fuels_now | string |
| updated | string |
| confirmations | integer |
| confirmationsFresh | integer |
| confidenceBase | integer |
| realCount | integer |

---

## GET /api/stations

Status

```
200 OK
```

Returns

```json
[
    {
        "osm_id": 268902927,
        "lat": 55.75,
        "lon": 37.61
    }
]
```

---

## GET /api/search

Status

```
200 OK
```

Returns

```json
[
    {
        "osm_id": 268902927,
        "name": "Газпромнефть"
    }
]
```

---

## GET /api/cities

Status

```
200 OK
```

Returns

```json
[
    {
        "id": 1,
        "name": "Москва"
    }
]
```

---

## GET /api/city/live

Status

```
200 OK
```

Observed fields

```json
{
    "stations": 0,
    "reports": 0,
    "active": 0
}
```

---

## GET /api/views

Status

```
200 OK
```

Observed response

```json
{
    "268902927": 43
}
```

---

## GET /api/thanks

Status

```
200 OK
```

Observed response

```json
{
    "count": 14
}
```

---

## GET /api/thanks/mine

Status

```
200 OK
```

Observed response

```json
{
    "stations": []
}
```

---

## GET /api/trust

Status

Anonymous request → **`404 {"detail":"Not Found"}`** (observed 2026-10-11). The endpoint is not exposed without a session token.

The earlier `{"trust": {}}` sample came from an authenticated/client-context call; the exact schema remains unknown.

---

## GET /api/cfg

Status

```
200 OK
```

Returns frontend configuration.

Observed response type

```json
{}
```

Configuration varies over time.

---

## POST /api/comments

### Success

Status

```
200 OK
```

Observed response

```json
{
    "ok": true
}
```

---

### Duplicate vote

Status

```
409 Conflict
```

Observed response

```json
{
    "detail": "revote_cooldown"
}
```

---

### Forbidden

Status

```
403 Forbidden
```

Frontend message

```
Available only from Russia.
```

---

### Too Many Requests

Status

```
429 Too Many Requests
```

Frontend message

```
Too many requests.
Try again later.
```

---

## POST /api/comments/{id}/report

### Success

```
200 OK
```

Observed frontend behavior

```
Thank you, we'll check it.
```

---

## POST /api/station-not-here

Success

```
200 OK
```

Observed frontend behavior

```
Thank you!
Sent to moderator.
```

---

## POST /api/station-suggestions/check

Possible responses

### Duplicate

```json
{
    "has_block": true,
    "candidates": []
}
```

---

### Pending

```json
{
    "has_pending": true,
    "pending": []
}
```

---

### Allowed

```json
{
    "has_block": false,
    "has_pending": false
}
```

---

## POST /api/station-suggestions

### Success

```
200 OK
```

Frontend

```
Suggestion submitted.
```

---

### Duplicate

```
409 Conflict
```

Observed

```json
{
    "already_pending": true,
    "candidates": []
}
```

---

### Forbidden

```
403 Forbidden
```

---

### Rate Limited

```
429 Too Many Requests
```

---

### Disabled

```
503 Service Unavailable
```

Frontend

```
Suggestions are temporarily disabled.
```

---

## GET /api/share

Observed response

```json
{}
```

Exact schema unknown.

---

## GET /api/share-snapshot

Observed response

Binary image or generated snapshot.

---

## GET /api/pwa

Observed response

PWA configuration object.

---

## GET /api/geoip

Observed response

```json
{
    "lat": 55.75,
    "lon": 37.61
}
```

---

## GET /api/reverse-city

Observed response

```json
{
    "city": "Москва"
}
```

---

## GET /api/rum

Response

```
204 No Content
```

or

```
200 OK
```

Used only for analytics.

---

## GET /api/px

Response

```
204 No Content
```

Analytics endpoint.

---

## Common Error Response

Observed format

```json
{
    "detail": "error_name"
}
```

Examples

```json
{
    "detail": "revote_cooldown"
}
```

---

## Known Detail Values

| Value | Meaning |
|---------|----------|
| revote_cooldown | Vote cooldown |
| banned | User blocked |
| already_pending | Suggestion already exists |

---

## Empty Response

Several endpoints may legitimately return

```json
{}
```

or

```json
[]
```

depending on available data.

---

## Extended Station Fields

Station payloads returned by `/api/nearby`, `/api/stations`, and `/api/search` carry additional fields beyond the minimal station object.

| Field | Type | Description |
|---------|------|-------------|
| `confirmations` | integer | Total number of historical confirmations |
| `confirmationsFresh` | integer | Confirmations within the recent freshness window |
| `confidenceBase` | integer | Backend trust/confidence score |
| `realCount` | integer | Underlying raw report count used for scoring |
| `updated` | unix timestamp | Timestamp of the last accepted report |
| `fuels_now` | string | Comma-separated list of currently available fuel grades (e.g. `92,95,98,DT`) |
| `limited` | boolean | Fuel limitation / restriction warning |
| `freshConflict` | object \| null | Most recent contradicting report, if any |
| `distance_km` | number | Distance from the query origin (`/api/nearby` only) |

Notes

- `updated` may be serialized as a unix timestamp (number) or an ISO string depending on the endpoint.
- `freshConflict` is `null` when no conflicting report is present, otherwise an object such as `{"status":"no","ageMin":14}`.
- `distance_km` is present only on nearby responses.
- Field presence varies by endpoint and by available data.

---

## Notes

This document reflects only the response formats observed through public client-side traffic inspection.

Actual server responses may evolve over time as the backend implementation changes.
