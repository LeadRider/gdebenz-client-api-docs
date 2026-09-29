# Reliability

This document describes how the GdeBenz web client behaves under unstable network conditions and how it improves reliability during communication with the backend.

---

## Overview

The frontend is designed to continue functioning even when some backend endpoints are temporarily unavailable.

Several requests are retried automatically or refreshed periodically.

Observed reliability mechanisms include:

- automatic retries
- periodic polling
- graceful degradation
- timeout recovery
- cache-friendly requests
- independent endpoint refresh

---

## Automatic Retries

Some requests are automatically retried after failure.

Observed behavior:

- network failures
- HTTP 504
- temporary backend overload

Example pattern:

```javascript
async function fetchWithRetry(url, retries = 2) {
    for (let i = 0; i < retries; i++) {
        const response = await fetch(url);

        if (response.ok)
            return response;

        if (response.status !== 504)
            break;
    }

    throw new Error("Request failed");
}
```

---

## 504 Recovery

The endpoint

```
GET /api/vt
```

occasionally returns

```
504 Gateway Timeout
```

The client simply retries later.

Example:

```
GET /api/vt
↓

504

↓

retry

↓

200 OK
```

The application continues working while waiting.

---

## Independent Polling

Each subsystem refreshes independently.

Examples:

| Endpoint | Independent |
|-----------|-------------|
| /api/vt | Yes |
| /api/rt | Yes |
| /api/nearby | Yes |
| /api/views | Yes |
| /api/comments | Yes |

Failure of one endpoint does not stop the others.

---

## Token Refresh

Authentication tokens are refreshed independently.

VT

```
GET /api/vt
```

RT

```
GET /api/rt
```

If one refresh fails, the other continues normally.

---

## Nearby Requests

Nearby station requests are repeatedly executed.

Example

```
GET /api/nearby
```

These requests continue regardless of previous failures.

The newest response replaces previous map data.

---

## Viewport Requests

Large viewport requests may require several seconds.

Example:

```
GET /api/stations
```

Observed durations:

- 2 s
- 3 s
- 4 s

The UI remains responsive while data loads.

---

## Non-blocking UI

The frontend does not block rendering while waiting for requests.

Examples:

- map remains interactive
- zoom continues working
- panning remains smooth
- markers appear progressively

---

## Graceful Degradation

Temporary endpoint failures affect only the corresponding feature.

Examples

Unavailable:

```
/api/vt
```

Result:

- voting temporarily unavailable

Available:

```
/api/nearby
```

Result:

- map continues working normally

---

## Periodic Refresh

Several endpoints are periodically refreshed.

Observed examples:

```
/api/rt

/api/vt

/api/nearby

/api/views
```

The client keeps displayed information current without requiring a page reload.

---

## Cache Busting

Some requests include a timestamp parameter.

Example:

```
GET /api/nearby?...&_=1783326272683
```

Purpose:

- bypass browser cache
- ensure fresh responses
- avoid stale station information

---

## Slow Requests

The frontend tolerates slow responses.

Observed durations:

| Endpoint | Typical |
|-----------|----------|
| /api/nearby | 20–3000 ms |
| /api/stations | 2000–4000 ms |
| /api/vt | up to 8000 ms |

Slow responses do not freeze the application.

---

## Parallel Requests

Multiple requests may execute simultaneously.

Example:

```
GET /api/nearby

GET /api/views

GET /api/comments

GET /api/vt

GET /api/rt
```

No strict ordering is required.

---

## Failure Isolation

Each request is handled independently.

Example:

```
/api/vt
↓

504
```

does not interrupt

```
/api/nearby

/api/views

/api/comments
```

The application continues operating with reduced functionality.

---

## Observed Reliability Characteristics

The client demonstrates the following reliability properties:

- automatic retry of selected requests
- tolerance of slow backend responses
- independent polling loops
- isolated endpoint failures
- progressive UI updates
- periodic token refresh
- graceful degradation
- cache bypass using timestamp parameters
- continued operation during temporary backend errors

---

## Notes

This document describes client-side behavior only.

Retry policies, timeout values, rate limiting, caching strategies, and backend failover mechanisms are implemented server-side and cannot be determined solely through client-side reverse engineering.
