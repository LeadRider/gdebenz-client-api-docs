# Trust, Badges & Eco

> Reverse-engineered reputation/eco systems used by the public frontend.

GdeBenz tracks driver reputation through a **trust badge** (`/api/trust`) and an **eco** contribution system (`/api/eco`). Comment authors also get reliability badges via `/api/comments-badges`.

---

## Trust badge

```
POST /api/trust
Content-Type: application/json

{ "fp": "<fingerprint>" }
```

The fingerprint comes from `Zt()`.

### Response

```json
{
  "status": "active",
  "confirmed": 5,
  "recovery": 0,
  "need": 10,
  "scope": "device"
}
```

| Field | Meaning |
|-------|---------|
| `status` | `locked` \| `active` — badge state |
| `confirmed` | Number of confirmed marks |
| `recovery` | Recovery progress |
| `need` | Marks needed for next level |
| `scope` | `device` or wider scope |

- When `status` changes `locked` → `active`, a toast is shown: *"Новый бэдж! … Бейдж «Надёжный»"*.
- If `scope === "device"`, the client retries once (`S(1)`) after a key sync step (`Ki()`).
- The badge UI draws `need` segments (`rb-seg`), filling `confirmed` of them.

---

## Eco marks

```
GET /api/eco/{osm_id}
```

Returns recent eco votes for a station:

```json
{
  "eco": 3,
  "marks": [
    { "c": 92, "t": 360, "on_site": true },
    { "c": 95, "t": 720, "on_site": false }
  ]
}
```

| Field | Meaning |
|-------|---------|
| `eco` | Aggregate eco value (or `null`) |
| `marks[]` | Individual eco marks |
| `c` | Comment id |
| `t` | Age in minutes (`Dx()`-based) |
| `on_site` | Marked while on-site |

### Undo

```
POST /api/eco/undo
```

Client caches per-station history in `ecoMarks[osm_id] = { ts, eco, marks }`.

---

## Comment badges

```
POST /api/comments-badges
Content-Type: application/json

{ "items": [[comment_id, author_id], ...] }
```

Response:

```json
{
  "reliable": [comment_id, ...],
  "tiers": { "<author_id>": 2 },
  "onsite": [comment_id, ...],
  "cos": { "<key>": "<value>" }
}
```

The client marks each comment id in `reliable`, stores author tiers in `tier[author_id]`, onsite flags in `onsite[id]` and merges `cos`.

---

## Notes

All information was obtained from the publicly distributed JavaScript bundle. No server-side source code or private implementation details are included.
