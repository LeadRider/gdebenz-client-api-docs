# Chats

> Reverse-engineered chat system used by the public frontend.

GdeBenz has a driver chat system organised as **city**, **brand** and **road** channels. All chat requests are read-mostly and use `credentials: "omit"` (no cookies), relying only on the visitor fingerprint / tokens. The server may disable the feature globally by returning `{ "off": true }`.

---

## Catalog

```
GET /api/chats/catalog
```

Timeout 8 s. Refreshed at most every 5 minutes (`3e5` ms). Response:

```json
{
  "off": false,
  "v": 1,
  "chats": [
    { "key": "moskva", "kind": "city", "name": "Москва", "open": true, "read_only": false, "members": 42 }
  ]
}
```

Alternative shape groups channels by kind:

```json
{
  "off": false,
  "v": 1,
  "kinds": {
    "city":  [ { "key": "moskva",  "n": "Москва", "open": true, "read_only": false, "members": 42 } ],
    "brand": [ ... ],
    "road":  [ ... ]
  }
}
```

| Field | Meaning |
|-------|---------|
| `off` | Server disables the chat system |
| `v` | Schema version (must be `1`) |
| `chats` / `kinds` | Flat list or grouped by kind |
| `key` | Channel key, validated against `/^[a-z0-9-]{1,40}$/` |
| `kind` | `city` \| `brand` \| `road` |
| `name` / `n` | Display name (truncated to 60 chars client-side) |
| `open` | Chat is open (defaults to `true`) |
| `read_only` / `ro` | Read-only channel |
| `members` | Member count (non-negative integer or `null`) |

---

## Heads (unread counters)

```
GET /api/chats/heads
```

Timeout 8 s, throttled to once every 3 minutes (`18e4` ms) when the chat view is not open, otherwise once a minute (`6e4` ms).

```json
{ "off": false, "heads": { "moskva": 3, "lukoil": 0 } }
```

- `heads[key]` = unread message count.
- Seen counters are kept client-side under `localStorage["cch_seen_<key>"]`.
- If `heads[key] <= seen`, the unread badge is cleared without fetching messages.

---

## Channel endpoint

The channel base path depends on `kind`:

```javascript
function chatUrl(suffix) {
  return (chat.kind === "city" ? "/api/chats/city/" : "/api/chats/")
    + encodeURIComponent(chat.key) + (suffix || "");
}
```

- `GET /api/chats/city/{key}` — city channel
- `GET /api/chats/{key}` — brand / road channel
- `GET …/messages` — poll messages (timeout 8 s, `cache: "no-store"`)

---

## Notifications

```
GET /api/chats/notifications?limit=30
```

`cache: "no-store"`. Returns:

```json
{
  "notifications": [
    {
      "id": "...",
      "excerpt": "Кофе тут лучше, чем бензин",
      "actors": ["Водитель"],
      "actors_total": 1,
      "my_excerpt": "...",
      "station": "Роснефть на Победы"
    }
  ]
}
```

`_maybeMore` is set when `notifications.length >= limit` (30), enabling pagination.

---

## My counts

```
GET /api/chats/counts/me
```

`cache: "no-store"`, throttled to once per 60 s.

```json
{ "comments": 12, "messages": 4 }
```

---

## System notice

```
GET /api/chat-notice?city={slug}
```

Fetched with `credentials: "omit"`, throttled to once every 5 minutes (`3e5` ms) per city slug.

```json
{ "notice": "..." }
```

Only used for `kind === "city"` channels.

---

## Polling summary

| Endpoint | Interval | Notes |
|----------|----------|-------|
| `/api/chats/catalog` | 5 min | 8 s timeout |
| `/api/chats/heads` | 3 min (1 min when chat view open) | 18 s timeout |
| `…/messages` | on demand | `cache: no-store` |
| `/api/chats/notifications` | on demand | limit 30 |
| `/api/chats/counts/me` | 60 s | cache 60 s |
| `/api/chat-notice` | 5 min | city only |

---

## Notes

All information was obtained from the publicly distributed JavaScript bundle. No server-side source code or private implementation details are included.
