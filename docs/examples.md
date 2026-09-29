# Examples

This document contains practical examples of interacting with the GdeBenz Client API.

---

## Contents

- Get Visitor Token
- Get Report Token
- Get Nearby Stations
- Search Stations
- Submit Vote
- Report Comment
- Report Missing Station
- Get Trust Information
- Get Views
- Share Snapshot
- Station Suggestion
- Get Suggestions
- Resolve Suggestion
- Get Thanks
- Get Configuration
- Get Cities
- Reverse City
- GeoIP
- City Live Data
- RUM
- PWA

---

## Get Visitor Token

### Request

```http
GET /api/vt
```

### Response

```json
{
    "vt":"2f8819c09b094bb48d4aa407",
    "ttl":1800
}
```

---

## Get Report Token

### Request

```http
GET /api/rt
```

### Response

```json
{
    "rt":"06b2295cbf9d79b7ed51490e"
}
```

---

## Get Nearby Stations

### Request

```http
GET /api/nearby?lat=55.75&lon=37.61&radius_km=20
```

### Response

```json
[
    {
        "osm_id":268902927,
        "name":"Газпромнефть",
        "status":"yes",
        "distance_km":0.8
    }
]
```

---

## Search Stations

### Request

```http
GET /api/search?q=лукойл
```

### Response

```json
[
    {
        "osm_id":123456789,
        "name":"Лукойл",
        "city":"Москва"
    }
]
```

---

## Submit Vote

### Request

```http
POST /api/comments
Content-Type: application/json
```

```json
{
    "osm_id":"268902927",
    "name":"Газпромнефть",
    "lat":55.75,
    "lon":37.61,
    "status":"yes",
    "text":"",
    "fp":"18ef73bd09d2fd1aabcc1029384756ab",
    "cf":"turnstile-token",
    "vt":"2f8819c09b094bb48d4aa407",
    "cvt":"9d55291b963b052d3567d04d",
    "vlat":55.75,
    "vlon":37.61
}
```

### Success

```http
HTTP/1.1 200 OK
```

---

## Submit Vote Without GPS

```json
{
    "osm_id":"268902927",
    "status":"queue",
    "fp":"18ef73bd09d2fd1aabcc1029384756ab",
    "vt":"2f8819c09b094bb48d4aa407"
}
```

---

## Submit Vote With Fuel Information

```json
{
    "osm_id":"268902927",
    "status":"yes",
    "text":"95,98,ДТ",
    "fp":"18ef73bd09d2fd1aabcc1029384756ab",
    "vt":"2f8819c09b094bb48d4aa407"
}
```

---

## Duplicate Vote

```http
HTTP/1.1 409 Conflict
```

```json
{
    "detail":"revote_cooldown"
}
```

---

## Forbidden

```http
HTTP/1.1 403 Forbidden
```

---

## Too Many Requests

```http
HTTP/1.1 429 Too Many Requests
```

---

## Report Comment

### Request

```http
POST /api/comments/{id}/report
X-RT: 06b2295cbf9d79b7ed51490e
```

No request body.

---

## Report Missing Station

```http
POST /api/station-not-here
```

```json
{
    "osm_id":"268902927",
    "visitor_id":"18ef73bd09d2fd1aabcc1029384756ab"
}
```

---

## Get Trust

```http
GET /api/trust
```

---

## Get Views

```http
GET /api/views?ids=268902927
```

---

## Share Snapshot

```http
POST /api/share-snapshot
```

Example body

```json
{
    "osm_id":"268902927",
    "status":"yes"
}
```

---

## Station Suggestion

```http
POST /api/station-suggestions
```

```json
{
    "name":"Газпромнефть",
    "source_url":"https://yandex.ru/maps/...",
    "lat":55.75,
    "lon":37.61,
    "source_type":"map",
    "visitor_id":"18ef73bd09d2fd1aabcc1029384756ab"
}
```

---

## Check Suggestion

```http
POST /api/station-suggestions/check
```

```json
{
    "name":"Газпромнефть",
    "source_url":"https://yandex.ru/maps/...",
    "lat":55.75,
    "lon":37.61,
    "visitor_id":"18ef73bd09d2fd1aabcc1029384756ab"
}
```

---

## My Suggestions

```http
GET /api/station-suggestions/mine
```

---

## Resolve Suggestion

```http
POST /api/station-suggestions/resolve
```

---

## Get Thanks

```http
GET /api/thanks?osm_id=268902927
```

---

## My Thanks

```http
GET /api/thanks/mine?fp=18ef73bd09d2fd1aabcc1029384756ab
```

---

## Get Configuration

```http
GET /api/cfg
```

---

## Cities

```http
GET /api/cities
```

---

## City Search

```http
GET /api/cities?q=Москва
```

---

## Reverse City

```http
GET /api/reverse-city?lat=55.75&lon=37.61
```

---

## GeoIP

```http
GET /api/geoip
```

---

## Live City Information

```http
GET /api/city/live?lat=55.75&lon=37.61
```

---

## RUM Metrics

```http
GET /api/rum?fcp=1234
```

---

## PWA Information

```http
GET /api/pwa
```

---

## Browser Token Refresh

```javascript
await vtRefresh();
console.log(window.__VT);
```

---

## Report Token Refresh

```javascript
await rtRefresh();
console.log(window.__RT);
```

---

## Browser Fingerprint

```javascript
const fp = await getFingerprint();

console.log(fp);
```

Example

```
18ef73bd09d2fd1aabcc1029384756ab
```

---

## Example Fetch Request

```javascript
const vt = await fetch("/api/vt").then(r => r.json());

const response = await fetch("/api/comments",{

    method:"POST",

    headers:{
        "Content-Type":"application/json"
    },

    body:JSON.stringify({

        osm_id:"268902927",

        status:"yes",

        fp:await getFingerprint(),

        vt:vt.vt

    })

});
```

---

## Example Error Handling

```javascript
if(response.status===403){

    console.log("Forbidden");

}

if(response.status===409){

    console.log("Vote cooldown");

}

if(response.status===429){

    console.log("Rate limited");

}
```

---

## Complete Vote Flow

```
GET /api/vt
        │
        ▼
Generate Fingerprint
        │
        ▼
Collect GPS
        │
        ▼
POST /api/comments
        │
        ▼
200 OK
        │
        ▼
Refresh Nearby Stations
```

---

## Complete Report Flow

```
GET /api/rt
        │
        ▼
Receive Report Token
        │
        ▼
POST /api/comments/{id}/report
        │
        ▼
200 OK
```

---

## Complete Suggestion Flow

```
Fill Form
      │
      ▼
Resolve Coordinates
      │
      ▼
POST /api/station-suggestions/check
      │
      ▼
No Duplicate
      │
      ▼
POST /api/station-suggestions
      │
      ▼
Suggestion Submitted
```

---

## Notes

All examples were reconstructed from the production JavaScript client.

Endpoints, payloads, and runtime behavior may change without notice as the service evolves.
