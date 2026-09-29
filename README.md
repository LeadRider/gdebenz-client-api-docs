GdeBenz Client API Documentation

Reverse-engineered client-side behavior specification of https://gdebenz.ru


Based on DevTools inspection, network tracing and frontend bundle analysis.

⚠️ Disclaimer

This project is not affiliated with GdeBenz.

This documentation describes observed frontend behavior, not backend implementation.

All endpoints listed here were inferred from browser network traffic.

System Overview

The application is a polling-based real-time map system for fuel station availability.

Key properties:

No WebSockets
No server push
Heavy polling of /api/nearby
Token-based anonymous voting system
Multiple unstable runtime token endpoints
Architecture Model
Frontend (SPA)
    ↓ polling loop
/api/nearby (high frequency)
/api/stations (viewport-based)
/api/comments (votes + reports)
/api/vt + /api/rt (runtime tokens)
    ↓
Backend (stateless REST + cache layer + DDoS protection)
Authentication Model (Anonymous)

There is no user authentication.

The system relies on:

1. Visitor Fingerprint

Stored in:

localStorage.gas_cid

Generated via:

getFingerprint()

Used across all mutation endpoints as:

fp: "<fingerprint>"
2. Runtime Token VT
GET /api/vt
Observed behavior
response time: 0.5s – 9s
intermittent 504 Gateway Timeout
frontend retries implicitly
required for voting
Response
{
  "vt": "string",
  "ttl": 1800
}
Stability
❌ not reliable under load
❌ can block voting flow if not cached
✔ must be reused, not re-fetched per request
3. Runtime Token RT
GET /api/rt
Observed behavior
fast (<100ms typical)
occasionally slow spikes
used as request header
Usage
X-RT: <token>
4. Cloudflare Turnstile (optional)

Used only for selected mutation flows:

cf: "<turnstile-token>"
Core API Endpoints
GET /api/nearby

Returns nearby gas stations.

Parameters
Param	Description
lat	latitude
lon	longitude
radius_km	search radius
Observed behavior
high-frequency polling (map drag / state updates)
duplicate requests are common
no request deduplication
_= cache buster often appended
Example
/api/nearby?lat=55.75&lon=38.70&radius_km=20
Characteristics
✔ fast (10–200ms typical)
❌ heavily spammed by frontend
❌ no debounce observed
GET /api/stations

Viewport-based station loader.

Parameters
Param	Description
lat1	bounding box
lon1	bounding box
lat2	bounding box
lon2	bounding box
Observed behavior
slow endpoint (1–4s typical)
occasional 504 under load
used during map viewport changes
GET /api/search

Search stations by query.

?q=lukoil
GET /api/views

Aggregated view counters for stations.

GET /api/comments/:osm_id

Returns station votes/comments.

POST /api/comments

Vote submission endpoint.

Payload
{
  "osm_id": "string",
  "name": "string",
  "lat": 0,
  "lon": 0,
  "status": "yes|no|queue|low",
  "text": "",
  "fp": "fingerprint",
  "vt": "vt-token",
  "cf": "turnstile-token"
}
Status meanings
Value	Meaning
yes	fuel available
no	no fuel
queue	queue
low	low fuel
Known issues
requires valid VT token
may fail if VT expired
subject to duplicate vote cooldown (409)
POST /api/share-snapshot

Generates station map snapshot image.

slow (2–5s)
used for sharing UI
GET /api/thanks

User engagement tracking endpoint.

Polling Behavior (IMPORTANT)

The frontend aggressively re-fetches data.

Observed loop:
/api/nearby → repeated calls every UI update
/api/stations → triggered on viewport change
/api/comments → triggered on station focus
/api/vt → retry-based token fetch
Issues observed:
duplicate identical requests
parallel overlapping requests
no AbortController usage
no request deduplication
cache-busting parameter _= frequently used
Failure Modes
/api/vt
Issue	Behavior
timeout	504
slow response	up to 9s
retry	implicit frontend retry
/api/stations
Issue	Behavior
overload	504
heavy query	1–4s latency
Rate Limiting Behavior (Observed)
no explicit client-side limit
backend likely protected by DDoS-Guard
bursts tolerated but throttled server-side
Storage Model
Key	Purpose
gas_cid	fingerprint
gas_votes	cached votes
gas_votes_t	timestamps
gas_theme	UI theme
gas_impact	user score
Technologies (Observed)
Vanilla JS SPA
Leaflet map engine
Marker clustering
DDoS-Guard protection layer
Yandex Metrica tracking
Cloudflare Turnstile
Service Worker caching
Heavy polling architecture (no push channel)
Key Behavioral Summary

This system is best described as:

A polling-heavy real-time map frontend with unstable token-protected mutation layer.

Not:

❌ pure REST API
❌ stable backend contract
❌ event-driven system
Notes

This document describes observed runtime behavior only.

Backend validation rules, ranking algorithms, and moderation logic are not exposed and remain server-side.

Documentation Index

- api.md — API overview and endpoint reference
- architecture.md — system and layer architecture
- authentication.md — anonymous auth and token flow
- changelog.md — version history
- client-behavior.md — observed client runtime behavior
- constants.md — frontend constants and enums
- data-models.md — payload and data model reference
- endpoints.md — full endpoint reference
- endpoints-table.md — endpoint/auth quick-reference tables
- errors.md — error codes and details
- examples.md — request/response examples
- functions.md — important frontend functions
- headers.md — HTTP headers used by the client
- network-flow.md — request lifecycle and sequencing
- objects.md — domain object reference
- polling-behavior.md — polling loop characteristics
- reliability.md — failure modes and stability notes
- requests.md — request payload reference
- responses.md — response format reference
- reverse-engineering.md — methodology and findings
- security.md — protection mechanisms
- state.md — runtime state variables
- storage.md — browser storage keys
- tokens.md — token reference
