# Client State

This document describes the browser runtime state used by the GdeBenz web client.

The application stores most runtime information inside global JavaScript objects.

---

## Global State Object

The primary application state is stored inside:

```javascript
S
```

Example:

```javascript
console.log(S)
```

---

## Main Properties

### Active Station

```javascript
S.active
```

Currently selected station.

Example:

```javascript
{
    osm_id: 268902927,
    name: "Газпромнефть",
    lat: 55.751,
    lon: 37.618,
    distance_km: 0.8
}
```

---

### Current Status

```javascript
S.curStatus
```

Possible values:

```
yes
queue
low
no
null
```

---

### Selected Status

```javascript
S.sel
```

Current status selected by the user before submission.

Example:

```javascript
"yes"
```

---

### Current Confidence

```javascript
S.curConf
```

Number of confirmations.

Example

```javascript
42
```

---

### Current Fuel List

```javascript
S.curFuels
```

Example

```javascript
"92,95,ДТ"
```

---

### Status Cache

```javascript
S.statuses
```

Dictionary:

```javascript
{
    osm_id: status
}
```

Example

```javascript
{
    "268902927":"yes",
    "182931233":"queue"
}
```

---

### Conflict Cache

```javascript
S.conflicts
```

Stores conflict information.

Example

```javascript
{
    "268902927":{
        status:"no",
        ageMin:12
    }
}
```

---

### Marker Collection

```javascript
S.markers
```

Leaflet marker objects.

Structure

```javascript
{
    osm_id: LeafletMarker
}
```

---

### Cluster Layer

```javascript
S.cluster
```

Leaflet MarkerCluster instance.

Methods

```
refreshClusters()
```

---

### Map Object

```javascript
S.map
```

Leaflet map instance.

Example methods

```javascript
S.map.setView(...)
S.map.getCenter()
S.map.getZoom()
S.map.invalidateSize()
```

---

### Pin Marker

```javascript
S.pinMark
```

Temporary draggable marker.

Used while adding stations.

---

### Detail Object

```javascript
S.det
```

Stores vote details.

Example

```javascript
{
    queue:"20-50",
    comment:"..."
}
```

---

### Fuel Selection

```javascript
S.fuel
```

Stores selected fuel grades.

Example

```javascript
{
    "92":true,
    "95":true,
    "ДТ":true
}
```

---

### View Counter

```javascript
S.curViews
```

Current station views.

---

## User State

Global object:

```javascript
USER
```

Example

```javascript
{
    lat:55.75,
    lon:37.61
}
```

---

## Location Flags

### GEO_OK

```javascript
GEO_OK
```

Location available.

Type

```
Boolean
```

---

### GEO_PRECISE

```javascript
GEO_PRECISE
```

High precision GPS.

---

### GEO_MANUAL

```javascript
GEO_MANUAL
```

Manual location selected.

---

### GEO_FRESH

```javascript
GEO_FRESH
```

Fresh coordinates available.

---

## Runtime Tokens

### Visitor Token

```javascript
window.__VT
```

Example

```javascript
"2f8819c09b094bb48d4aa407"
```

---

### Report Token

```javascript
window.__RT
```

Example

```javascript
"06b2295cbf9d79b7ed51490e"
```

---

### Comment Token

```javascript
window._cvt
```

Example

```javascript
{
    osm:"268902927",
    tok:"9d55291b963b052d3567d04d"
}
```

---

### Cloudflare Token

```javascript
window._cfToken
```

Turnstile verification token.

---

## Fingerprint Cache

```javascript
_fp
```

Cached browser fingerprint.

Generated once per session.

---

## Vote Tracking

### Last Station

```javascript
_lastVoteOsm
```

Last voted station.

---

### On-site Vote

```javascript
_lastVoteOnSite
```

Boolean.

True if vote submitted within approximately 300 meters.

---

## Impact Counter

```javascript
_impactTotal
```

Used for statistics.

---

## Vote Timeout

```javascript
_vtT
```

Timer used for hiding the "Thank you" dialog.

---

## Picked Station

```javascript
window._pickedId
```

Station selected by Smart Pick.

---

```javascript
window._pickedAt
```

Selection timestamp.

---

## Fuel Reminder

```javascript
window._fuelNudged
```

Whether the user has already been reminded to select fuel grades.

---

## Demo Mode

```javascript
DEMO
```

Boolean.

If enabled, votes are simulated locally.

---

## Station Status Constants

```javascript
ST
```

Example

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

```javascript
FUEL_GRADES
```

Example

```javascript
[
    "92",
    "95",
    "98",
    "100",
    "ДТ",
    "Газ"
]
```

---

## Local Storage

The client persists several values locally.

| Key | Description |
|------|-------------|
| gas_cid | Visitor identifier |
| gas_votes | Local vote history |
| gas_votes_t | Vote timestamps |
| gas_theme | Selected theme |
| geo_primed | Geolocation initialized |

---

## Runtime Lifecycle

Typical application state flow:

```
Page Load
        │
        ▼
Load Configuration
        │
        ▼
Refresh VT Token
        │
        ▼
Refresh RT Token
        │
        ▼
Initialize Map
        │
        ▼
Load Nearby Stations
        │
        ▼
Select Station
        │
        ▼
Update S.active
        │
        ▼
Render Status
        │
        ▼
User Vote
        │
        ▼
Update Local State
        │
        ▼
POST /api/comments
        │
        ▼
Refresh Nearby Stations
```
