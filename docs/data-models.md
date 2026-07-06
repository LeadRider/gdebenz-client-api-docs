## Station

Represents a gas station entity returned by `/api/nearby` and `/api/stations`.

### Fields

| Field | Type | Description |
|------|------|-------------|
| osm_id | string | OpenStreetMap identifier |
| name | string | Station name |
| brand | string | Fuel brand (Lukoil, Shell, etc.) |
| lat | number | Latitude |
| lon | number | Longitude |
| status | object | Aggregated fuel availability |
| prices | object | Optional fuel prices |
| updated_at | number | Last update timestamp |
| distance | number | Distance from query point (nearby only) |

### Status object

| Field | Type | Meaning |
|------|------|--------|
| yes | number | Votes "fuel available" |
| no | number | Votes "no fuel" |
| queue | number | Queue reports |
| low | number | Low fuel reports |

## NearbyResponse

Returned by `/api/nearby`.

### Fields

| Field | Type | Description |
|------|------|-------------|
| stations | Station[] | List of nearby stations |
| cache | boolean | Whether response is cached |
| ttl | number | Cache TTL |

## StationsViewportResponse

Returned by `/api/stations`.

### Fields

| Field | Type |
|------|------|
| stations | Station[] |
| bounds | object |
| zoom | number |

{
  "lat1": 0,
  "lon1": 0,
  "lat2": 0,
  "lon2": 0
}

## VT Token

Returned by `/api/vt`.

```json
{
  "vt": "string",
  "ttl": number
}


---

## 5. RT Token Model

```md
## RT Token

Returned by `/api/rt`.

```json
{
  "rt": "string"
}


---

## 6. Comment Model (у тебя есть endpoint, но нет полной структуры)

```md
## Comment

Used in `/api/comments`.

### Fields

| Field | Type |
|------|------|
| osm_id | string |
| name | string |
| lat | number |
| lon | number |
| status | string |
| text | string |
| fp | string |
| vt | string |
| cvt | string |
| created_at | number |
| likes | number (optional) |
| dislikes | number (optional) |

## ViewsResponse

### Fields

| Field | Type |
|------|------|
| views | object |

### Views object

Map:

```json
{
  "station_id": number,
  "views": number
}


---

## 8. ShareSnapshot Model

```md
## ShareSnapshot

Returned by `/api/share-snapshot`.

### Fields

| Field | Type |
|------|------|
| image_url | string |
| width | number |
| height | number |
| osm_id | string |

## ThanksResponse

Returned by `/api/thanks` and `/api/thanks/mine`.

### Fields

| Field | Type |
|------|------|
| user_id | string |
| thanks_count | number |
| recent | array |

## GeoIPResponse

### Fields

| Field | Type |
|------|------|
| lat | number |
| lon | number |
| country | string |
| city | string |

## ReverseCityResponse

| Field | Type |
|------|------|
| city | string |
| region | string |
| country | string |

## ConfigResponse

Returned by `/api/cfg`.

### Fields

| Field | Type |
|------|------|
| version | string |
| features | object |
| limits | object |
| endpoints | object |

## Fingerprint

Generated via `getFingerprint()`.

Stored in:
- localStorage.gas_cid

Used in:
- comments
- voting
- suggestions

## CVT Token (optional)

Structure:

```json
{
  "osm": "string",
  "tok": "string"
}
