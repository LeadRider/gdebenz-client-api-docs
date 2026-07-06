# Polling Behavior

This document describes the **observed polling behavior** of the GdeBenz frontend.

The information below was collected through:

- browser DevTools
- frontend JavaScript analysis
- runtime network inspection
- repeated interaction with the public web application

This document describes **observed client behavior only**.

---

# Overview

The application maintains its user interface using **HTTP polling**.

No persistent transport mechanisms were observed, including:

- WebSocket
- Server-Sent Events (SSE)
- WebRTC

Instead, the frontend periodically issues HTTP requests to synchronize application state with the backend. This corresponds to a classic short-polling architecture. :contentReference[oaicite:0]{index=0}

---

# Polling Targets

The frontend continuously requests data from several endpoints.

| Endpoint | Purpose |
|----------|----------|
| `/api/nearby` | Nearby stations |
| `/api/stations` | Visible map stations |
| `/api/vt` | Runtime voting token |
| `/api/rt` | Runtime request token |
| `/api/views` | View counters |
| `/api/comments/{id}` | Station comments |
| `/api/comments/{id}/recent` | Recent comments |
| `/api/thanks/mine` | User thanks |

---

# Primary Polling Endpoint

The most frequently requested endpoint is

```
GET /api/nearby
```

Example

```
GET /api/nearby?lat=55.75&lon=38.70&radius_km=20
```

Observed behavior:

- called repeatedly
- refreshed during map interaction
- refreshed after station selection
- refreshed after vote submission
- refreshed after location updates

---

# Viewport Updates

Visible stations are loaded separately.

Endpoint

```
GET /api/stations
```

Parameters

```
lat1
lon1
lat2
lon2
```

Requests occur whenever the visible map bounds change.

Typical sequence

```text
Map moved
      │
      ▼
Viewport changed
      │
      ▼
GET /api/stations
      │
      ▼
Markers updated
```

---

# Nearby Refresh Cycle

Observed sequence

```text
Application starts
        │
        ▼
Location available
        │
        ▼
GET /api/nearby
        │
        ▼
Render nearby stations
        │
        ▼
Map interaction
        │
        ▼
GET /api/nearby
```

---

# Request Duplication

During observation the frontend may issue multiple identical requests.

Example

```text
/api/nearby
/api/nearby
/api/nearby
/api/nearby
```

Characteristics

- identical URL
- identical parameters
- overlapping execution
- independent responses

No client-side request deduplication was observed.

---

# Parallel Requests

Multiple requests may exist simultaneously.

Example

```text
GET /api/nearby
GET /api/stations
GET /api/views
GET /api/comments
```

These requests execute independently.

---

# Cache Busting

Some polling requests include a timestamp parameter.

Example

```
GET /api/nearby?...&_=1783326272683
```

Purpose

- bypass browser cache
- force fresh backend response

---

# Runtime Token Polling

The frontend periodically refreshes runtime tokens.

Endpoints

```
GET /api/vt
GET /api/rt
```

Observed characteristics

VT

- slower
- may require several seconds
- occasional HTTP 504
- refreshed automatically

RT

- usually faster
- refreshed independently
- used in request headers

---

# Comment Refresh

When a station is selected the frontend requests:

```
GET /api/comments/{osm_id}
```

and

```
GET /api/comments/{osm_id}/recent
```

This refresh occurs independently of nearby polling.

---

# View Counter Refresh

Station statistics are requested through

```
GET /api/views
```

Observed request

```
GET /api/views?ids=...
```

Multiple station identifiers may be requested together.

---

# Polling Triggers

Observed triggers include

- application startup
- map movement
- viewport changes
- station selection
- vote submission
- returning to map
- location changes

---

# Retry Behavior

Some endpoints appear to be retried automatically.

Observed endpoints

```
/api/vt
/api/nearby
```

Observed situations

- HTTP 504
- temporary timeout
- slow response

The retry implementation is performed by the frontend.

---

# Response Timing

Observed characteristics

## /api/nearby

Typical

```
20–250 ms
```

Occasionally

```
500–3000 ms
```

---

## /api/stations

Typical

```
1–4 seconds
```

Large viewport requests may take longer.

---

## /api/vt

Observed

```
500 ms
```

up to

```
8–9 seconds
```

Occasional

```
504 Gateway Timeout
```

---

## /api/rt

Observed

```
50–300 ms
```

Generally faster than VT.

---

# Request Pipeline

Typical polling sequence

```text
User moves map
        │
        ▼
Viewport updated
        │
        ├─────────────► GET /api/stations
        │
        └─────────────► GET /api/nearby
                              │
                              ▼
                      Update visible stations
```

---

# Polling Characteristics

Observed properties

- HTTP polling
- JSON responses
- independent requests
- asynchronous updates
- no persistent connections
- cache-busting query parameters
- repeated synchronization
- runtime token refresh

---

# Observed Limitations

The frontend currently shows the following behavior:

- duplicate requests may occur
- identical requests may execute in parallel
- responses may arrive out of order
- polling continues during active interaction
- some endpoints may temporarily return HTTP 504

These behaviors were observed during runtime and should not necessarily be interpreted as implementation defects.

---

# Summary

The GdeBenz frontend uses a **polling-based synchronization model**.

Instead of maintaining a persistent connection, the client repeatedly requests updated information through REST endpoints.

This architecture is simple and widely compatible, but results in repeated HTTP traffic and occasional duplicate requests during intensive user interaction. :contentReference[oaicite:1]{index=1}
