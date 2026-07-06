# Network Flow

This document describes the observed network communication flow of the GdeBenz web client.

The information presented here is based entirely on client-side reverse engineering using browser DevTools, network inspection, and analysis of the frontend JavaScript bundle.

---

# Overview

The application is a single-page web application (SPA) that communicates exclusively through HTTPS.

All client communication uses REST-style endpoints located under:

```
/api/*
```

Most requests exchange JSON payloads, while some endpoints return images or other content types.

---

# Startup Flow

A typical page load follows this sequence:

```
Browser

↓

Load HTML

↓

Load CSS

↓

Load JavaScript bundles

↓

Load runtime configuration

↓

Generate visitor fingerprint

↓

Request RT token

↓

Request VT token

↓

Determine initial map position

↓

Load visible stations

↓

Render map
```

---

# Initial Requests

Immediately after startup the client typically requests:

```
GET /api/rt

GET /api/vt

GET /api/cfg

GET /api/nearby

GET /api/views
```

Depending on the current page and viewport, additional requests may be issued.

---

# Authentication Flow

The client does not perform traditional login.

Instead it prepares anonymous client identifiers.

```
Generate fingerprint

↓

Store in localStorage

↓

Request RT

↓

Request VT

↓

Application ready
```

The generated values are later attached to selected requests.

---

# Map Flow

When the map becomes visible:

```
Map initialized

↓

Current viewport calculated

↓

GET /api/stations

↓

Station list received

↓

Markers rendered
```

Viewport changes trigger additional requests.

---

# Nearby Flow

Nearby stations are requested using:

```
GET /api/nearby
```

Typical sequence:

```
Map center changes

↓

Build request

↓

Send request

↓

Receive JSON

↓

Update markers

↓

Refresh UI
```

---

# Viewport Updates

Zooming or panning the map causes:

```
Viewport changed

↓

Calculate bounds

↓

GET /api/stations

↓

Replace visible stations
```

Only stations inside the visible area are requested.

---

# Voting Flow

Submitting a station status follows this sequence:

```
User selects status

↓

Collect station information

↓

Read fingerprint

↓

Read VT token

↓

Read optional CVT token

↓

Read Turnstile token (if enabled)

↓

POST /api/comments

↓

Receive result

↓

Update station UI
```

---

# Station Details

Opening a station may generate additional requests.

Example:

```
User opens station

↓

GET /api/comments/{osm_id}

↓

GET /api/comments/{osm_id}/recent

↓

GET /api/views

↓

Render station details
```

---

# Reporting Flow

Reporting incorrect station information:

```
User submits report

↓

POST /api/comments/{osm_id}/report

↓

Receive confirmation
```

---

# Station Suggestion Flow

Adding a missing station:

```
User enters information

↓

POST /api/station-suggestions/check

↓

Duplicate validation

↓

POST /api/station-suggestions

↓

Confirmation
```

---

# Share Flow

Sharing a station:

```
User selects Share

↓

POST /api/share-snapshot

↓

Receive share identifier

↓

Generate share link
```

---

# Thanks Flow

Displaying vote acknowledgements:

```
GET /api/thanks

↓

GET /api/thanks/mine

↓

Render thanks information
```

---

# Statistics Flow

View counters are requested independently.

```
Collect station IDs

↓

GET /api/views

↓

Receive counters

↓

Update UI
```

---

# Token Refresh Flow

RT token:

```
Timer

↓

GET /api/rt

↓

Replace cached token
```

VT token:

```
Timer

↓

GET /api/vt

↓

Replace cached token
```

Both refresh independently.

---

# Polling Flow

Several requests are repeated periodically.

Observed examples:

```
GET /api/rt

GET /api/vt

GET /api/nearby

GET /api/views
```

Polling continues while the application remains open.

---

# Parallel Requests

Multiple requests may execute simultaneously.

Example:

```
GET /api/nearby

GET /api/views

GET /api/comments

GET /api/rt

GET /api/vt
```

The client does not require sequential execution.

---

# Error Recovery

Temporary failures do not stop the application.

Observed behavior:

```
Request

↓

504 Gateway Timeout

↓

Retry

↓

200 OK
```

Other requests continue normally.

---

# Cache Busting

Some requests include a timestamp parameter.

Example:

```
GET /api/nearby?...&_=1783326272683
```

This prevents stale cached responses.

---

# External Requests

Besides the API, the frontend communicates with several external services.

Observed examples:

```
Yandex Metrica

Cloudflare Turnstile

Tile CDN

Logo CDN
```

These services are independent from the primary REST API.

---

# High-Level Communication Diagram

```
Browser
    │
    ▼
Frontend Application
    │
    ├──────────────► /api/rt
    │
    ├──────────────► /api/vt
    │
    ├──────────────► /api/nearby
    │
    ├──────────────► /api/stations
    │
    ├──────────────► /api/comments
    │
    ├──────────────► /api/views
    │
    ├──────────────► /api/share-snapshot
    │
    └──────────────► /api/thanks
```

---

# Observed Characteristics

The client exhibits the following networking behavior:

- HTTPS-only communication
- REST-style API
- JSON-based data exchange
- asynchronous requests
- independent polling loops
- parallel network requests
- periodic token refresh
- viewport-based loading
- automatic retry of selected requests
- cache busting using timestamp parameters
- graceful handling of temporary backend failures

---

# Notes

This document describes the observed client-side network flow only.

Internal backend routing, database interactions, message queues, load balancers, caching layers, and server-side processing cannot be determined solely through client-side reverse engineering. :contentReference[oaicite:0]{index=0}
