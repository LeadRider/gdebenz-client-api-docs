# Architecture

This document describes the **observed client-side architecture** of the GdeBenz web application.

The information below is based on:

- frontend JavaScript analysis
- browser DevTools
- network traffic inspection
- runtime behavior

No backend source code was used.

---

## High-Level Overview

The application is a **Single Page Application (SPA)** that communicates with the backend exclusively through HTTP requests.

Unlike many modern map applications, it does **not** use:

- WebSockets
- Server-Sent Events (SSE)
- WebRTC
- GraphQL subscriptions

Instead, the frontend relies on **continuous HTTP polling** to keep the interface synchronized with backend data.

---

## Architecture Diagram

```text
                    Browser
                       │
                       ▼
            Single Page Application
                       │
         ┌─────────────┼─────────────┐
         │             │             │
         ▼             ▼             ▼
   Runtime State   Local Storage   Map Engine
         │             │             │
         └─────────────┼─────────────┘
                       │
                 HTTP REST API
                       │
      ┌────────────────┼────────────────┐
      │                │                │
      ▼                ▼                ▼
 Station Data     Voting API      Runtime Tokens
      │                │                │
      └────────────────┼────────────────┘
                       │
                   Backend
```

---

## Main Components

The frontend can be divided into several logical components.

### Map Layer

Responsible for:

- displaying stations
- clustering markers
- viewport tracking
- map movement
- loading visible stations

Primary endpoint:

```
GET /api/stations
```

---

### Nearby Layer

Maintains nearby stations around the current user location.

Endpoint:

```
GET /api/nearby
```

Observed behavior:

- frequently refreshed
- multiple consecutive requests
- identical requests may occur

---

### Voting Layer

Responsible for:

- station status
- comments
- fuel availability
- reports

Endpoints:

```
POST /api/comments
GET /api/comments/{osm_id}
GET /api/comments/{osm_id}/recent
POST /api/comments/{osm_id}/report
```

---

### Runtime Token Layer

Before mutation requests the frontend periodically refreshes runtime tokens.

Endpoints:

```
GET /api/vt
GET /api/rt
```

Observed behavior:

- automatic refresh
- cached in memory
- reused until expiration

---

### Station Suggestion Layer

Allows users to submit missing stations.

Endpoints:

```
POST /api/station-suggestions
POST /api/station-suggestions/check
POST /api/station-suggestions/resolve
GET /api/station-suggestions/mine
```

---

### Analytics Layer

Collects anonymous usage metrics.

Observed integrations:

- Yandex Metrica
- internal pixel endpoints

Examples:

```
/api/views
/api/px
/api/rum
```

---

## Runtime State

The frontend maintains several independent runtime states.

Examples include:

- current viewport
- selected station
- current location
- nearby stations
- cached comments
- runtime tokens
- visitor fingerprint

Most state exists only in memory.

---

## Persistent Storage

Several values are stored in Local Storage.

Known keys:

| Key | Purpose |
|------|----------|
| gas_cid | Visitor fingerprint |
| gas_votes | Vote cache |
| gas_votes_t | Vote timestamps |
| gas_theme | Theme |
| gas_impact | User statistics |

---

## Request Flow

A typical session follows this sequence.

```text
Application start
        │
        ▼
Load configuration
        │
        ▼
Generate fingerprint
        │
        ▼
Fetch runtime tokens
        │
        ▼
Determine location
        │
        ▼
Load nearby stations
        │
        ▼
Load viewport stations
        │
        ▼
User interaction
        │
        ▼
Voting / Comments / Reports
```

---

## Polling Model

The application uses polling rather than persistent connections.

Observed polling targets include:

```
/api/nearby
/api/vt
/api/rt
/api/views
```

Characteristics:

- repeated requests
- no WebSocket upgrade
- no SSE connection
- HTTP-only communication

---

## Request Lifecycle

Typical request flow:

```text
UI Event
    │
    ▼
Frontend validation
    │
    ▼
Token validation
    │
    ▼
HTTP request
    │
    ▼
JSON response
    │
    ▼
UI update
```

---

## Token Dependencies

Mutation endpoints depend on runtime tokens.

```text
Vote
 │
 ├── Fingerprint
 ├── VT
 ├── RT
 └── Optional Turnstile
```

Read-only endpoints generally do not require tokens.

---

## Error Handling

Observed client behavior:

- retries selected requests
- displays notification messages
- keeps cached data when possible
- continues operating after temporary failures

Typical HTTP responses:

```
200 OK
403 Forbidden
409 Conflict
429 Too Many Requests
500 Internal Server Error
503 Service Unavailable
504 Gateway Timeout
```

---

## Reliability Characteristics

Observed during runtime:

### /api/nearby

- usually fast
- frequently requested
- duplicate requests may occur

---

### /api/stations

- noticeably slower
- viewport dependent
- large responses

---

### /api/vt

Observed behavior:

- can take several seconds
- occasional 504 Gateway Timeout
- automatically retried by frontend

---

### /api/rt

Generally faster than VT.

Used for authenticated request headers.

---

## Network Characteristics

Observed protocol:

```
HTTPS
HTTP/2
JSON
gzip compression
```

The frontend communicates only through HTTPS.

No binary protocol has been observed.

---

## Security Model

The application does not require user accounts.

Instead it combines several anonymous mechanisms:

- visitor fingerprint
- runtime tokens
- optional Turnstile verification
- server-side validation
- rate limiting

---

## Client Architecture Summary

The frontend architecture can be summarized as:

- Single Page Application
- REST-based communication
- polling-driven updates
- anonymous visitor model
- runtime token validation
- local browser persistence
- viewport-based map loading
- asynchronous request pipeline

---

## Limitations

This document describes **observed frontend behavior only**.

It does **not** describe:

- backend implementation
- database schema
- moderation workflow
- internal caching
- business rules
- scoring algorithms
- server-side validation

Those components are not publicly observable and therefore are outside the scope of this documentation.
