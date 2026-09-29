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

Generation process

1. Generate random gas_cid if missing
2. Store in LocalStorage
3. Create Canvas fingerprint
4. Collect browser information
5. Compute SHA-256 hash

Collected information includes

- navigator.platform
- navigator.language
- hardwareConcurrency
- screen.width
- screen.height
- timezone
- canvas rendering

Hash algorithm

```
SHA-256
```

Output

```
32 hexadecimal characters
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

Example payload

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
    "vlon":37.61
}
```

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
