# Storage

This document describes the client-side storage mechanisms used by the GdeBenz web application.

The information was obtained through browser DevTools, frontend JavaScript analysis, and runtime observation.

---

# Overview

The frontend stores a limited amount of persistent data inside the browser.

Observed storage mechanisms:

- localStorage
- Cookies

No IndexedDB usage was observed during analysis.

---

# localStorage

Persistent client-side data is stored using the Web Storage API.

Example:

```javascript
localStorage.getItem(key)
localStorage.setItem(key, value)
```

Data survives browser restarts unless manually cleared. :contentReference[oaicite:0]{index=0}

---

# Observed Keys

## gas_cid

Persistent anonymous visitor fingerprint.

Example:

```text
gas_cid
```

Value:

```text
94ce59237f5399e439da6df72add4556
```

Used by:

- voting
- comments
- thanks
- station suggestions

---

## gas_votes

Stores previously submitted votes.

Typical content:

```json
{
    "1659090648": true,
    "1700231943": true
}
```

Purpose:

- duplicate vote detection
- local UI state

---

## gas_votes_t

Stores vote timestamps.

Example:

```json
{
    "1659090648": 1783326047
}
```

Purpose:

- vote cooldown
- client-side timing

---

## gas_theme

Stores selected UI theme.

Observed values:

```text
light
```

```text
dark
```

---

## gas_impact

Stores locally cached user impact score.

Purpose:

- display only

No server authority was observed.

---

# Cookies

The application also relies on HTTP cookies.

Observed cookies include:

| Cookie | Purpose |
|----------|----------|
| __ddg1_ | DDoS-Guard |
| __ddg8_ | DDoS-Guard |
| __ddg9_ | DDoS-Guard |
| __ddg10_ | DDoS-Guard |
| _ym_uid | Yandex Metrica |
| _ym_d | Yandex Metrica |
| _ym_isad | Yandex Metrica |
| _ym_visorc | Yandex Metrica |

Cookies are automatically managed by the browser.

---

# Runtime Variables

Some values exist only during the current page session.

Examples:

```javascript
window.__RT
```

Runtime authentication token.

---

```javascript
window._cvt
```

Optional CVT token.

Example:

```json
{
    "osm":"1256947521",
    "tok":"9d55291b963..."
}
```

---

# Session Memory

Several values are stored only in JavaScript memory.

Observed examples:

- current viewport
- loaded stations
- active filters
- selected station
- map state
- polling timers

These values disappear after page reload.

---

# Fingerprint Storage

The visitor fingerprint is generated once.

Flow:

```
Generate fingerprint

↓

Store in localStorage

↓

Reuse for future requests
```

The fingerprint remains stable until browser storage is cleared.

---

# Token Storage

RT token

```
window.__RT
```

VT token

```
window.__VT
```

These tokens are periodically refreshed.

They are not permanently stored in localStorage.

---

# Vote Cache

After submitting a vote the frontend immediately updates local state.

Typical flow:

```
Vote submitted

↓

Update gas_votes

↓

Update gas_votes_t

↓

Refresh station UI
```

This improves responsiveness before subsequent synchronization with the backend.

---

# Clearing Storage

Removing browser storage resets local client state.

Effects include:

- new visitor fingerprint
- cleared vote history
- reset theme preference
- cleared cached impact score

Server-side data remains unaffected.

---

# Storage Lifetime

| Storage | Lifetime |
|----------|----------|
| localStorage | Persistent |
| Runtime variables | Until page reload |
| Cookies | Defined by server expiration |

---

# Security

No sensitive credentials were observed in client storage.

Not observed:

- passwords
- API keys
- OAuth tokens
- JWT tokens
- refresh tokens

Authentication relies on short-lived runtime tokens obtained from the backend.

---

# Observed Characteristics

The frontend uses browser storage for:

- anonymous visitor identification
- vote cache
- vote timestamps
- UI preferences
- impact display
- runtime state

No IndexedDB or WebSQL usage was observed during reverse engineering.

---

# Notes

This document describes only client-side browser storage.

Additional session state or persistence mechanisms may exist on the backend and cannot be determined solely through client-side reverse engineering. The persistence characteristics of `localStorage` are defined by the browser's Web Storage API. :contentReference[oaicite:1]{index=1}
