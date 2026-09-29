# Reverse Engineering

This document describes the methodology, findings, and limitations of the reverse engineering process performed on the public GdeBenz web client.

> **Disclaimer**
>
> This repository documents only information that is publicly accessible through the production web application.
> No private infrastructure, authentication bypasses, or server-side code were accessed.
> All observations were obtained through standard browser developer tools and publicly delivered JavaScript assets.

---

## Objectives

The reverse engineering effort had several goals:

- Document the public API.
- Understand client-server communication.
- Recover runtime objects.
- Identify authentication mechanisms.
- Document request/response formats.
- Describe client-side architecture.
- Produce developer documentation.

---

## Scope

The analysis covered only publicly accessible client-side resources.

Included:

- HTML
- CSS
- JavaScript
- JSON responses
- XHR requests
- Fetch requests
- Runtime objects
- Browser storage
- Network traffic

Not included:

- Server source code
- Database
- Internal APIs
- Administrative interfaces
- Authentication backend
- Infrastructure

---

## Environment

The analysis was performed using standard browser developer tools.

Primary tools included:

- Network Inspector
- Console
- Sources
- Storage Inspector
- Fetch/XHR monitoring

No binary analysis tools were required.

---

## Public Assets

Main application

```
https://gdebenz.ru/
```

Main JavaScript bundle

```
https://gdebenz.ru/vendor/app.127f4dd831f0.js
```

Observed third-party libraries

```
leaflet.js
```

```
leaflet.markercluster.js
```

```
Yandex Metrica
```

```
Yandex Ads
```

---

## Methodology

The reverse engineering process consisted of several stages.

### Stage 1

Network inspection.

Goals

- discover endpoints
- inspect HTTP methods
- inspect responses

---

### Stage 2

JavaScript analysis.

Goals

- recover functions
- recover constants
- identify runtime variables
- identify state objects

---

### Stage 3

Runtime inspection.

Using browser console:

```javascript
window
```

```javascript
Object.keys(window)
```

```javascript
window.__VT
```

```javascript
window.__RT
```

---

### Stage 4

Function inspection.

Example

```javascript
submitComment.toString()
```

```javascript
getFingerprint.toString()
```

```javascript
renderStatusBlock.toString()
```

---

### Stage 5

Runtime interception.

Observed

- Fetch requests
- JSON payloads
- Tokens
- Headers

---

### Stage 6

Documentation.

Recovered information was organized into Markdown documentation.

---

## Client Architecture

The application is implemented as a single-page application.

Main components:

```
Browser
        │
        ▼
Application State
        │
        ▼
UI Rendering
        │
        ▼
API Requests
        │
        ▼
Server
```

---

## Runtime Objects

Observed global objects include:

```
S
```

```
ST
```

```
USER
```

```
SG
```

```
window.__VT
```

```
window.__RT
```

```
window._cfToken
```

```
window._cvt
```

---

## Runtime State

The primary application state is stored inside

```javascript
S
```

Examples

```javascript
S.active
```

```javascript
S.sel
```

```javascript
S.map
```

```javascript
S.statuses
```

```javascript
S.markers
```

---

## Recovered Endpoints

Observed endpoints include

```
/api/vt
```

```
/api/rt
```

```
/api/comments
```

```
/api/search
```

```
/api/stations
```

```
/api/nearby
```

```
/api/views
```

```
/api/trust
```

```
/api/share
```

```
/api/share-snapshot
```

```
/api/station-not-here
```

```
/api/station-suggestions
```

```
/api/station-suggestions/check
```

```
/api/station-suggestions/mine
```

```
/api/station-suggestions/resolve
```

```
/api/thanks
```

```
/api/thanks/mine
```

```
/api/cfg
```

```
/api/city/live
```

```
/api/cities
```

```
/api/reverse-city
```

```
/api/geoip
```

```
/api/pwa
```

```
/api/px
```

```
/api/rum
```

---

## Authentication Discovery

Observed mechanisms

- Visitor Token
- Report Token
- Browser Fingerprint
- Cloudflare Turnstile
- Comment Token

No authentication credentials were exposed.

---

## Fingerprint Analysis

The browser fingerprint is generated using

- Canvas
- Platform
- Language
- Hardware concurrency
- Screen resolution
- Time zone

Hash algorithm

```
SHA-256
```

---

## Token Analysis

Recovered runtime variables

```
window.__VT
```

```
window.__RT
```

Observed lifetime

```
1800 seconds
```

Automatic refresh

```
15 minutes
```

---

## Local Storage

Recovered keys

```
gas_votes
```

```
gas_votes_t
```

```
gas_cid
```

```
gas_theme
```

```
geo_primed
```

---

## UI Reconstruction

Recovered UI components

- Status cards
- Fuel selector
- Vote dialog
- Share dialog
- Map controls
- Smart Pick
- Nearby list
- Suggest station form

---

## Recovered Functions

Major functions identified

```
submitComment()
```

```
selectStatus()
```

```
renderStatusBlock()
```

```
renderFuel()
```

```
showVoteThanks()
```

```
getFingerprint()
```

```
vtRefresh()
```

```
rtRefresh()
```

```
reportNotHere()
```

```
sgSubmit()
```

More than one hundred functions were identified throughout the client bundle.

---

## Request Reconstruction

POST requests were reconstructed using

- Fetch interception
- Runtime inspection
- Function analysis

Observed fields

```
osm_id
status
text
fp
cf
vt
vlat
vlon
```

---

## Response Reconstruction

Observed JSON responses were documented for

- Tokens
- Nearby stations
- Station information
- Suggestions
- Errors
- Trust
- Views

---

## Security Analysis

Observed protections

- HTTPS
- CSP
- HSTS
- Turnstile
- Visitor Token
- Browser Fingerprint
- Vote cooldown
- Rate limiting
- Geolocation validation

---

## Limitations

The following components cannot be reconstructed from the client alone:

- Database schema
- Moderation logic
- Token generation
- Internal APIs
- Administrative interface
- Server-side validation
- Business rules
- Anti-abuse heuristics

---

## Confidence Levels

| Component | Confidence |
|------------|------------|
| Public endpoints | High |
| Request format | High |
| Response format | High |
| Runtime variables | High |
| UI logic | High |
| Client state | High |
| Authentication flow | Medium |
| Server validation | Low |
| Database | Unknown |

---

## Files Produced

The reverse engineering effort resulted in documentation for:

- README.md
- API.md
- Authentication.md
- Requests.md
- Responses.md
- Objects.md
- Endpoints.md
- Functions.md
- Constants.md
- State.md
- Tokens.md
- Security.md
- Errors.md
- Examples.md
- Changelog.md
- Reverse-Engineering.md

---

## Ethical Considerations

This project was conducted using only publicly available resources distributed to every browser visiting the production website.

No exploitation, vulnerability testing, privilege escalation, authentication bypass, or unauthorized access was performed.

The goal of this repository is documentation, interoperability research, and educational analysis of the public client-side application.

---

## Summary

The GdeBenz web client is a modern single-page application that communicates with a REST-style backend through JSON APIs. The client includes browser fingerprinting, rotating visitor tokens, geolocation support, Cloudflare Turnstile integration, and a structured runtime state management system.

Although the server-side implementation remains proprietary, the publicly distributed client provides sufficient information to accurately reconstruct the majority of the public API, request formats, runtime objects, and application behavior. This documentation represents those findings in a structured, developer-friendly format.
