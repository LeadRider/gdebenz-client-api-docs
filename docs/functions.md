# Functions

This document describes the core runtime functions discovered in the public GdeBenz client.

---

## Table of Contents

- vtRefresh()
- rtRefresh()
- rtH()
- getFingerprint()
- markVoted()
- clearVote()
- getVotes()
- getVoteTs()
- votedRecently()
- go()

---

## vtRefresh()

### Purpose

Downloads a fresh Visitor Token (VT) from the backend.

The Visitor Token is required when submitting votes.

---

### Signature

```javascript
async function vtRefresh()
```

---

### HTTP Request

```
GET /api/vt
```

---

### Response

```json
{
    "vt":"2f8819c09b094bb48d4aa407",
    "ttl":1800
}
```

---

### Updates

```javascript
window.__VT
```

---

### Source

```javascript
async function vtRefresh(){
    try{
        const r = await fetch("/api/vt",{cache:"no-store"});
        if(r.ok){
            const j = await r.json();
            window.__VT = j.vt || "";
        }
    }catch(e){}
}
```

---

### Called From

Page initialization

Visibility change

15-minute timer

---

### Refresh Interval

```javascript
900000
```

15 minutes

---

## rtRefresh()

### Purpose

Downloads the current Report Token.

---

### Signature

```javascript
async function rtRefresh()
```

---

### HTTP Request

```
GET /api/rt
```

---

### Updates

```javascript
window.__RT
```

---

### Source

```javascript
async function rtRefresh(){
    const r = await fetch("/api/rt",{cache:"no-store"});
    ...
}
```

---

### Used By

Station reporting

Abuse protection

---

## rtH()

### Purpose

Builds the HTTP header containing the Report Token.

---

### Signature

```javascript
function rtH()
```

---

### Returns

```javascript
{
    "X-RT": window.__RT || ""
}
```

---

### Example

```javascript
fetch(url,{
    headers:rtH()
});
```

---

## getFingerprint()

### Purpose

Generates a persistent browser fingerprint.

---

### Signature

```javascript
async function getFingerprint()
```

---

### Returns

```
Promise<String>
```

---

### Example Result

```
18ef73bd09d2fd1aabcc1029384756ab
```

---

### Storage

Cached in

```javascript
_fp
```

Persistent ID

```
gas_cid
```

---

### Generation Steps

1.

Check cached fingerprint.

2.

Read localStorage.

3.

Generate random ID if missing.

4.

Create Canvas.

5.

Render text.

6.

Collect browser data.

7.

Calculate SHA-256.

8.

Return first 32 characters.

---

### Browser Properties Used

Platform

Language

Hardware threads

Screen resolution

Canvas image

Timezone

---

### Hash Algorithm

```
SHA-256
```

---

### Canvas Rendering

The client renders

```
ГдеБЕНЗ
```

onto an invisible canvas before hashing.

---

### Uses

Vote submission

Suggestions

Reports

Visitor identification

---

## markVoted()

### Purpose

Stores a successful vote locally.

---

### Signature

```javascript
markVoted(osm_id,status)
```

---

### Parameters

| Parameter | Type |
|------------|------|
| osm_id | Number |
| status | String |

---

### Writes

```
gas_votes
```

and

```
gas_votes_t
```

---

### Example

```javascript
markVoted(
    268902927,
    "yes"
);
```

---

## clearVote()

### Purpose

Removes a locally stored vote.

---

### Signature

```javascript
clearVote(osm_id)
```

---

### Deletes

Vote

Timestamp

---

### Storage

```
gas_votes
```

```
gas_votes_t
```

---

## getVotes()

### Purpose

Loads locally cached votes.

---

### Signature

```javascript
getVotes()
```

---

### Returns

```javascript
{
    "268902927":"yes",
    "123456789":"queue"
}
```

---

### Source

Uses

```javascript
localStorage
```

---

## getVoteTs()

### Purpose

Returns timestamps of previous votes.

---

### Signature

```javascript
getVoteTs()
```

---

### Example

```json
{
    "268902927":1751738354000
}
```

---

## votedRecently()

### Purpose

Determines whether the user has already voted recently.

---

### Signature

```javascript
votedRecently(osm_id)
```

---

### Returns

```
Boolean
```

---

### Cooldown

```
14400000 ms
```

4 hours

---

### Logic

```
now - vote_timestamp < 4 hours
```

---

## go()

### Purpose

Switches between major application pages.

---

### Signature

```javascript
go(view)
```

---

### Parameters

| Value | Description |
|---------|------------|
| home | Home screen |
| map | Map |
| saved | Saved stations |

---

### Internal Actions

Changes active tab

Updates CSS classes

Shows/hides header

Initializes map

Refreshes layout

Invalidates Leaflet size

Loads map data

---

### Related Functions

ensureMap()

refreshMapSheet()

onMapMove()

---

## Runtime Initialization

The following code runs automatically during startup:

```javascript
window.__VT="";

vtRefresh();

setInterval(vtRefresh,900000);

window.__RT="";

rtRefresh();

setInterval(rtRefresh,600000);
```

---

## Summary

This section documents the fundamental runtime services used throughout the application:

- Visitor Token refresh
- Report Token refresh
- Browser fingerprint generation
- Vote cache management
- Navigation
- Runtime initialization

These functions form the foundation upon which all higher-level features (voting, reporting, suggestions, sharing, and rendering) are built.

---

## selectStatus()

### Purpose

Selects the current fuel status before submission.

---

### Signature

```javascript
selectStatus(status)
```

---

### Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| status | String | Selected station status |

---

### Supported Values

| Value | Meaning |
|--------|---------|
| yes | Fuel available |
| queue | Queue |
| low | Low fuel |
| no | No fuel |

---

### Updates

```javascript
S.sel
```

---

### Called By

Status buttons

Vote panel

---

## submitComment()

### Purpose

Submits a station status update to the server.

---

### Signature

```javascript
async function submitComment()
```

---

### Endpoint

```
POST /api/comments
```

---

### Required Data

| Field | Required |
|--------|----------|
| osm_id | Yes |
| name | Yes |
| lat | Yes |
| lon | Yes |
| status | Yes |
| text | Yes |
| fp | Yes |
| vt | Yes |

---

### Optional Fields

| Field | Description |
|--------|-------------|
| cf | Cloudflare Turnstile token |
| cvt | Cached verification token |
| vlat | User latitude |
| vlon | User longitude |

---

### Example Payload

```json
{
    "osm_id":268902927,
    "status":"yes",
    "text":"92,95,ДТ",
    "fp":"18ef73...",
    "vt":"2f8819c09b094bb48d4aa407"
}
```

---

### Success Actions

- Save local vote
- Update marker
- Refresh share card
- Show confirmation
- Update counters

---

### Possible Responses

| Code | Meaning |
|------|---------|
| 200 | Vote accepted |
| 403 | Region restricted |
| 409 | Vote cooldown |
| 429 | Rate limit |

---

## composeDetail()

### Purpose

Builds the human-readable station description.

---

### Signature

```javascript
composeDetail(status,data)
```

---

### Returns

Examples

```
92,95,ДТ
```

```
Большая очередь
```

```
≈20–50 машин
```

---

### Used By

Vote submission

Share cards

Station cards

---

## updateShareCard()

### Purpose

Refreshes station share information after voting.

---

### Signature

```javascript
updateShareCard()
```

---

### Updates

- Fuel list
- Status
- Queue information
- Timestamp

---

## stationShareOn()

### Purpose

Enables sharing UI after a successful vote.

---

### Signature

```javascript
stationShareOn()
```

---

### Trigger

Successful vote submission.

---

## shareAskShow()

### Purpose

Displays the "Share this station" prompt.

---

### Signature

```javascript
shareAskShow()
```

---

### Delay

```javascript
6000 ms
```

Displayed approximately six seconds after a successful vote.

---

## closePanel()

### Purpose

Closes the station details panel.

---

### Signature

```javascript
closePanel()
```

---

### Called After

- Vote submission
- Cancel
- Swipe down

---

## toast()

### Purpose

Displays a temporary notification.

---

### Signature

```javascript
toast(message)
```

---

### Examples

```
Vote submitted
```

```
Too many requests
```

```
Already voted
```

```
Fuel updated
```

---

## showError()

### Purpose

Displays an error dialog.

---

### Signature

```javascript
showError(error)
```

---

### Used For

HTTP errors

Network failures

Unexpected exceptions

---

## showSuccess()

### Purpose

Displays a success notification.

---

### Signature

```javascript
showSuccess(text)
```

---

### Triggered After

- Vote
- Report
- Suggestion

---

## reportStation()

### Purpose

Reports an invalid or missing station.

---

### Signature

```javascript
async function reportStation()
```

---

### Endpoint

```
POST /api/station-not-here
```

---

### Authentication

Uses

```
X-RT
```

header.

---

### Payload

```json
{
    "osm_id":268902927,
    "fp":"18ef73..."
}
```

---

## sendThanks()

### Purpose

Registers a "Thanks" reaction.

---

### Signature

```javascript
sendThanks()
```

---

### Endpoint

```
GET /api/thanks
```

---

## loadMyThanks()

### Purpose

Downloads the user's previous thanks.

---

### Signature

```javascript
loadMyThanks()
```

---

### Endpoint

```
GET /api/thanks/mine
```

---

### Authentication

Requires browser fingerprint.

---

## markConflict()

### Purpose

Marks a conflicting station status.

---

### Signature

```javascript
markConflict(osm_id)
```

---

### Effect

Highlights stations with conflicting user reports.

---

## updateVoteCounters()

### Purpose

Updates vote statistics shown in the interface.

---

### Signature

```javascript
updateVoteCounters()
```

---

### Updates

- Total votes
- Recent reports
- User counters

---

## setViewSnap()

### Purpose

Stores the current station view snapshot.

---

### Signature

```javascript
setViewSnap(osm_id, views)
```

---

### Parameters

| Parameter | Description |
|-----------|-------------|
| osm_id | Station ID |
| views | Current view count |

---

### Purpose

Avoids unnecessary UI refreshes.

---

## Summary

These functions implement the application's voting workflow:

- Status selection
- Vote submission
- Report submission
- Share card updates
- Notifications
- Conflict handling
- View tracking
- Thank reactions

Together they provide the complete client-side logic for submitting and managing user-generated station reports.

## Functions

This section documents the functions responsible for downloading station data, searching, filtering, and updating map contents.

---

## loadStations()

### Purpose

Downloads all stations currently visible inside the map viewport.

---

### Signature

```javascript
async function loadStations()
```

---

### HTTP Request

```
GET /api/stations
```

---

### Query Parameters

| Parameter | Description |
|------------|-------------|
| lat1 | South latitude |
| lon1 | West longitude |
| lat2 | North latitude |
| lon2 | East longitude |

---

### Example

```
GET /api/stations?lat1=55.75&lon1=37.60&lat2=55.80&lon2=37.65
```

---

### Returns

```json
[
    {
        "osm_id":268902927,
        "brand":"Газпромнефть",
        "lat":55.75,
        "lon":37.61
    }
]
```

---

### Updates

- Marker cache
- Cluster layer
- Visible station list
- Map statistics

---

## loadNearby()

### Purpose

Loads nearby stations around the user's position.

---

### Signature

```javascript
async function loadNearby(lat, lon)
```

---

### HTTP Request

```
GET /api/nearby
```

---

### Example

```
GET /api/nearby?lat=55.75&lon=37.70&radius_km=20
```

---

### Parameters

| Name | Type |
|------|------|
| lat | Number |
| lon | Number |
| radius_km | Number |

---

### Returns

Station array sorted by distance.

---

### Called From

- Initial page load
- GPS update
- Manual refresh
- Search result selection

---

## refreshStations()

### Purpose

Reloads visible stations.

---

### Signature

```javascript
refreshStations()
```

---

### Actions

- Clears outdated markers
- Downloads fresh data
- Updates clusters
- Refreshes sidebar

---

## reloadStations()

### Purpose

Forces a complete station reload.

---

### Signature

```javascript
reloadStations()
```

---

### Difference

Unlike `refreshStations()`, cached objects are discarded before downloading new data.

---

## searchStations()

### Purpose

Searches stations by user query.

---

### Signature

```javascript
searchStations(query)
```

---

### HTTP Request

```
GET /api/search?q=
```

---

### Example

```javascript
searchStations("Лукойл")
```

---

### Response

```json
[
    {
        "osm_id":268902927,
        "brand":"Лукойл"
    }
]
```

---

### Updates

Search panel

Search suggestions

Result list

---

## clearSearch()

### Purpose

Clears the current search.

---

### Signature

```javascript
clearSearch()
```

---

### Actions

- Removes search text
- Hides suggestions
- Restores nearby stations

---

## loadCities()

### Purpose

Searches available cities.

---

### Signature

```javascript
loadCities(query)
```

---

### Endpoint

```
GET /api/cities
```

---

### Example

```
GET /api/cities?q=Москва
```

---

### Returns

List of matching cities.

---

## reverseCity()

### Purpose

Determines city by coordinates.

---

### Signature

```javascript
reverseCity(lat, lon)
```

---

### Endpoint

```
GET /api/reverse-city
```

---

### Parameters

| Name | Type |
|------|------|
| lat | Number |
| lon | Number |

---

### Returns

```json
{
    "city":"Москва"
}
```

---

## geoIp()

### Purpose

Gets approximate user location from IP address.

---

### Signature

```javascript
geoIp()
```

---

### Endpoint

```
GET /api/geoip
```

---

### Uses

Fallback when GPS is unavailable.

---

## loadCityLive()

### Purpose

Downloads live city statistics.

---

### Signature

```javascript
loadCityLive(lat, lon)
```

---

### Endpoint

```
GET /api/city/live
```

---

### Example

```
GET /api/city/live?lat=55.75&lon=37.61
```

---

### Displays

- Number of active stations
- Recent reports
- User activity
- Live updates

---

## onMapMove()

### Purpose

Handles map movement.

---

### Signature

```javascript
onMapMove()
```

---

### Triggered By

- Drag
- Zoom
- Resize
- GPS movement

---

### Actions

- Calculates new bounds
- Requests visible stations
- Updates clusters
- Refreshes nearby list

---

## updateVisibleStations()

### Purpose

Updates the list of stations currently visible on screen.

---

### Signature

```javascript
updateVisibleStations()
```

---

### Updates

- Sidebar
- Marker visibility
- Distance sorting

---

## filterStations()

### Purpose

Applies current filters.

---

### Signature

```javascript
filterStations()
```

---

### Supported Filters

- Fuel available
- Queue
- Empty
- Brand
- Distance

---

## sortStations()

### Purpose

Sorts station list.

---

### Signature

```javascript
sortStations()
```

---

### Sorting Modes

- Distance
- Activity
- Reports
- Name

---

## updateStationCounters()

### Purpose

Updates counters displayed in the interface.

---

### Signature

```javascript
updateStationCounters()
```

---

### Counters

- Visible stations
- Nearby stations
- Search results
- Active reports

---

## refreshNearbyPanel()

### Purpose

Refreshes the nearby stations sidebar.

---

### Signature

```javascript
refreshNearbyPanel()
```

---

### Called After

- GPS update
- Map movement
- Station refresh
- Search reset

---

## Summary

These functions implement the application's data-loading pipeline:

- Station download
- Nearby search
- City lookup
- Reverse geocoding
- Search engine
- Filtering
- Sorting
- Sidebar updates
- Map synchronization

Together they provide the core data flow between the client and the backend, ensuring that visible stations and search results remain synchronized with the current map position and user interactions.
