# Authentication

> Reverse-engineered authentication and request validation used by the public frontend.

Unlike traditional APIs, the gdebenz.ru client API does not use user accounts or OAuth authentication for public operations. Instead, it relies on several temporary validation mechanisms to reduce spam, abuse, and automated submissions.

---

## Overview

The frontend currently uses the following validation mechanisms:

| Mechanism | Required | Purpose |
|-----------|----------|---------|
| VT Token | Yes (POST) | Vote validation |
| RT Token | Some requests | Request validation |
| Fingerprint | Yes | Visitor identification |
| CVT Token | Optional | Comment verification |
| Cloudflare Turnstile | Optional | Bot protection |
| Geo Validation | Optional | Location verification |

---

## VT Token (Vote Token)

The Vote Token is a temporary token issued by the server.

Endpoint:

```
GET /api/vt
```

Example response:

```json
{
    "vt": "2f8819c09b094bb48d4aa407",
    "ttl": 1800
}
```

Fields

| Field | Description |
|---------|-------------|
| vt | Temporary vote token |
| ttl | Lifetime in seconds |

Observed lifetime

```
1800 seconds
```

The frontend automatically refreshes the token every 15 minutes.

Client implementation:

```javascript
async function vtRefresh() {
    const r = await fetch("/api/vt", {
        cache: "no-store"
    });

    if (r.ok) {
        const j = await r.json();
        window.__VT = j.vt || "";
    }
}
```

The current token is stored in:

```javascript
window.__VT
```

---

## RT Token (Request Token)

The Request Token is used by selected endpoints.

Endpoint

```
GET /api/rt
```

Example

```json
{
    "rt":"06b2295cbf9d79b7ed51490e",
    "ttl":1800
}
```

Stored in

```javascript
window.__RT
```

Header

```
X-RT: <token>
```

Helper function

```javascript
function rtH() {
    return {
        "X-RT": window.__RT || ""
    };
}
```

Refresh interval

```
600 seconds
```

---

## Visitor Fingerprint

Every client generates a persistent fingerprint.

Function

```
getFingerprint()
```

Generation process (exact, from bundle)

1. Read `localStorage.gas_cid`
2. If missing, try IndexedDB store `kv`
3. If still missing, generate `gas_cid` = 16 random bytes (128-bit) hex-encoded via `crypto.getRandomValues`
4. If `gas_cid` matches `/^[a-f0-9]{16,64}$/`, persist it (localStorage + IndexedDB) and **return it directly** as the fingerprint
5. Otherwise fall back to a canvas fingerprint hashed with SHA-256

Important: the random `gas_cid` path is the normal case, so in practice `fp` is a 32-char hex string from 16 random bytes — it is **not** the canvas hash. The canvas/SHA-256 path only runs when `gas_cid` is absent or invalid.

Canvas fallback input string (exact concatenation):

```
canvas.toDataURL("image/png")
  + "|" + screen.width + "x" + screen.height
  + "|" + navigator.language
  + "|" + Intl.DateTimeFormat().resolvedOptions().timeZone
```

Canvas rendering (220x50):

- fill `#1a1a2e`
- green `#22c55e` bold 15px Arial text `ГдеБЕНЗ`
- light-blue `rgba(100,160,255,.85)` 11px monospace text `navigator.platform + "|" + navigator.hardwareConcurrency`

Hash algorithm

```
SHA-256
```

Output

```
32 hexadecimal characters (first 32 hex chars of the digest)
```

Example

```
b41c2fd5f89cb1db94f174d527a84211
```

---

## Local Storage

The fingerprint is persisted using

```
gas_cid
```

Example

```
localStorage["gas_cid"]
```

Additional keys

```
gas_votes
gas_votes_t
gas_theme
geo_primed
```

---

## CVT Token

Some vote submissions include a CVT token.

Observed object

```javascript
window._cvt = {
    osm: "...",
    tok: "..."
}
```

Submitted as

```json
{
    "cvt":"9d55291b963b052d3567d04d"
}
```

Only sent when

```
window._cvt.osm === current_osm_id
```

Purpose

- Additional request verification
- Anti-abuse
- Vote correlation

---

## Cloudflare Turnstile

The frontend supports Cloudflare Turnstile.

Request field

```json
{
    "cf":"..."
}
```

Obtained from

```javascript
window._cfToken
```

Used only when available.

Purpose

- Bot detection
- Automated request mitigation

---

## Geo Verification

Some submissions include precise GPS coordinates.

Additional request fields

```json
{
    "vlat":55.7558,
    "vlon":37.6173
}
```

Conditions

- Geolocation enabled
- High accuracy
- Fresh position
- Manual mode disabled

Frontend flags

```
GEO_OK
GEO_PRECISE
GEO_FRESH
```

---

## Vote Request

Base payload (always sent):

```json
{
    "osm_id":"268902927",
    "name":"Газпромнефть",
    "lat":55.75,
    "lon":37.61,
    "status":"yes",
    "text":"",
    "fp":"b41c2fd5f89cb1db94f174d527a84211",
    "cf":"",
    "vt":"2f8819c09b094bb48d4aa407"
}
```

Conditionally added fields (from bundle):

| Field | Condition | Meaning |
|-------|-----------|---------|
| `cvt` | `window._cvt.osm === osm_id` | Comment/onsite verification token |
| `vlat`, `vlon` | geolocation available and precise (<= 0.3 km) | GPS verification coords |
| `fc` | FC feature enabled (`1`), or `0` when station is not FC | Fuel-card flag |
| `cash` | `wk && window._cashOn` | Cash-price flag |
| `prices` | `v2base` enabled and station outside geofence | Fuel price object |

Full example (all optional fields present):

```json
{
    "osm_id":"268902927",
    "name":"Газпромнефть",
    "lat":55.75,
    "lon":37.61,
    "status":"yes",
    "text":"",
    "fp":"b41c2fd5f89cb1db94f174d527a84211",
    "cf":"",
    "vt":"2f8819c09b094bb48d4aa407",
    "cvt":"9d55291b963b052d3567d04d",
    "vlat":55.75,
    "vlon":37.61,
    "fc":1,
    "cash":1
}
```

The POST uses a 15 s timeout (`v("/api/comments", 15000, {...})`). On `429`/`409` the client reads the JSON `detail` field to drive cooldown UI.

Related endpoints:

- `POST /api/comments-onsite` — body `{comment_id, osm_id, cvt}` (only when the visitor is within 0.3 km of the station). Requires authorization: anonymous call returns **`401 {"detail":"Unauthorized"}`**, unlike the public `/api/comments`.
- `POST /api/comments-badges` — body `{items: [[comment_id, author_id], ...]}`. Public; response `{reliable:[], onsite:[], cos:{}, tiers:{}}`.

### Schema validation

The vote schema (`/api/comments`) requires `osm_id`, `name`, `lat`, `lon`, `status`, `text`. Missing required fields produce **`422`** (FastAPI/Pydantic), which is distinct from the geographic **`403`**.

### Infrastructure notes

- Served behind **`ddos-guard`**; sets `__ddg8_`, `__ddg9_`, `__ddg10_` cookies; API responses carry `x-cache: BYPASS`.
- CSP `connect-src` reveals a second API host: **`https://api.gdebenz.ru`**, plus CDN **`https://cdn.gdebenz.org`**.
- Security headers: `x-frame-options: DENY`, HSTS, `permissions-policy` restricting geolocation to self.

---

## Token Refresh

Observed refresh intervals

| Token | Interval |
|---------|----------|
| VT | 900 seconds |
| RT | 600 seconds |

Tokens are also refreshed when

- page becomes visible
- application starts

---

## Rate Limiting

Observed responses

```
HTTP 429
```

Frontend message

```
Too many requests.
Try again later.
```

---

## Duplicate Protection

Duplicate submissions return

```
HTTP 409
```

Possible server responses

```
revote_cooldown
```

Frontend message

```
This station can only be updated every 4 hours.
```

---

## Geographic Restrictions

Observed response

```
HTTP 403
```

Frontend message

```
Available only from Russia.
```

---

## Security Layers

Observed protections

- VT temporary token
- RT request token
- Visitor fingerprint
- Cloudflare Turnstile
- Cooldown protection
- Duplicate detection
- Rate limiting
- Optional GPS verification
- CVT verification

---

## Authentication Flow

```
Browser

    │

    ├─────────────── GET /api/vt
    │
    ├─────────────── GET /api/rt
    │
    ├─────────────── Generate Fingerprint
    │
    ├─────────────── Optional Turnstile
    │
    ├─────────────── Optional GPS
    │
    ▼

Submit Vote

{
    vt,
    fp,
    cf,
    cvt,
    vlat,
    vlon
}

        │

        ▼

Server Validation

        │

        ▼

Accepted / Rejected
```

---

## Notes

This documentation describes the publicly observable authentication mechanisms implemented by the frontend application.

No server-side source code, private keys, proprietary algorithms, or confidential implementation details are included.

All information was obtained through analysis of publicly accessible JavaScript code and HTTP traffic.
