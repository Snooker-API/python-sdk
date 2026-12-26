# Snooker API: Python client

The official Python client for the [Snooker API](https://snookerapi.net): snooker results since 1927 with frame scores, live scores, tournament draws, players, head to head, world rankings, century breaks and every official 147.

[Website](https://snookerapi.net) · [Documentation](https://snookerapi.net/documentation) · [Get a free key](https://snookerapi.net/sign-up/) · [Plans](https://snookerapi.net/pricing) · [Support](https://snookerapi.net/support)

```python
from snookerapi import Client

snooker = Client("snk_live_...")

for match in snooker.matches.yesterday().items():
    one, two = match["player_one"], match["player_two"]
    print(match["event"]["name"], one["name"], one["score"], two["score"], two["name"])
```

That runs on the free key.

## Contents

- [What the data covers](#what-the-data-covers)
- [Install](#install)
- [Quick start](#quick-start)
- [What the free key opens](#what-the-free-key-opens)
- [Recipes](#recipes): [find an event](#find-an-event) · [a tournament draw](#a-tournament-draw) · [frame by frame](#a-match-frame-by-frame) · [head to head](#head-to-head) · [player statistics](#a-players-statistics) · [world rankings](#world-rankings) · [centuries and 147s](#centuries-and-147s) · [live scores](#live-scores) · [pandas](#results-into-pandas)
- [Every endpoint](#every-endpoint)
- [Paging](#paging)
- [Async](#async)
- [Errors](#errors)
- [Limits and retries](#limits-and-retries)
- [Settings](#settings)
- [Questions](#questions)

## What the data covers

| | |
|---|---|
| **Events** | Tournaments since the first World Championship in 1927: ranking events, invitationals, the women's and seniors' tours, Q School, Q Tour and amateur championships |
| **Matches** | More than 60,000 on the professional tour alone, with round, score, date and result |
| **Frames** | The points in each frame, and breaks of 50 and over with who made them |
| **Draws** | Every round in order, with the match each winner goes on to |
| **Players** | Profiles, titles, form, season by season statistics and head to head |
| **Rankings** | The world ranking lists, by season or as they stood on a day |
| **Breaks** | Centuries by event, player and season, and every officially recognised 147 |
| **Now** | Scores and frames as matches are played |

Older matches often have a result without their frames. `snooker.events.coverage(event_id)` says how much an event holds, and the [coverage page](https://snookerapi.net/data/) counts it all.

## Install

```bash
pip install git+https://github.com/Snooker-API/python-sdk
```

Python 3.9 or newer. The only dependency is [httpx](https://www.python-httpx.org).

## Quick start

1. Get a [free key](https://snookerapi.net/sign-up/). No card is needed.
2. Set it as `SNOOKER_API_KEY`, or pass it to `Client("snk_live_...")`.
3. Ask for something:

```python
from datetime import date
from snookerapi import Client

with Client() as snooker:
    for m in snooker.matches.list(date.today(), status="scheduled").items():
        print(m["date"], m["event"]["name"], m["player_one"]["name"], "v", m["player_two"]["name"])
```

An answer behaves like the data inside it, and also tells you about the call:

```python
player = snooker.players.get("pl_ra6m6b4g")
player["name"]                              # "Wu Yize"
player.data                                 # the plain dict
player.meta                                 # paging, and notes on the answer
player.rate_limit.quota_remaining           # calls left
```

There are more ready-to-run scripts in [`examples/`](examples).

## What the free key opens

Every endpoint here, for yesterday, today and the matches ahead, at 50 calls a day and 30 a minute. The paid plans read the whole record from 1927.

A call for older data raises `UpgradeRequiredError`, and `plan_needed` names the plan that opens it.

## Recipes

### Find an event

```python
for e in snooker.events.list(q="world snooker championship", per_page=10):
    print(e["id"], e["name"], e["venue"], e["winner"]["name"] if e["winner"] else "")
```

Ids never change, so you only look one up once. `snooker.events.tours()` lists the tours and the seasons each one covers.

### A tournament draw

```python
draw = snooker.events.draw("ev_80r2d1px")                       # the 2026 World Championship
for r in draw["draw"]:
    print(r["round"], "best of", r["best_of"])
    for m in r["matches"]:
        print("  ", m["player_one"]["name"], m["score_one"], m["score_two"], m["player_two"]["name"])

snooker.events.draw("ev_80r2d1px", stage="qualifying")
```

### A match, frame by frame

```python
match = snooker.matches.get("mt_fse5w2by")
for f in match["frames"]:
    print(f["number"], f["points_one"], f["points_two"], f["breaks_one"], f["breaks_two"])

for b in snooker.matches.breaks("mt_fse5w2by", min_points=100):
    print("frame", b["frame_number"], b["player"]["name"], b["points"])
```

### Head to head

```python
h = snooker.players.head_to_head("pl_ra6m6b4g", "pl_w2c64qam")
print(h["meetings"], "matches,", h["wins_a"], "to", h["wins_b"], "and frames", h["frames_a"], "to", h["frames_b"])
for m in h.items():
    print(m["date"], m["event"]["name"], m["player_one"]["score"], m["player_two"]["score"])
```

### A player's statistics

```python
wu = snooker.players.stats("pl_ra6m6b4g")
for row in wu:
    s = row["statistics"]
    print(row["season"], s["won"], "of", s["played"], "won,", s["century_breaks"], "centuries")
print(wu.meta["totals"]["highest_break"])

# the best of a season, by any figure
for row in snooker.players.leaders("2025-26", sort="century_breaks", per_page=10):
    print(row["rank"], row["player"]["name"], row["statistics"]["century_breaks"])
```

### World rankings

```python
for row in snooker.rankings.list("2025-26", per_page=16):
    print(row["position"], row["player"]["name"])

snooker.rankings.list(as_of="2024-05-01")                       # the list in force that day
snooker.rankings.list("2025-26", player_id="pl_ra6m6b4g")       # one player's place in every list
```

### Centuries and 147s

```python
for c in snooker.breaks.centuries(event_id="ev_80r2d1px").items(max=20):
    print(c["points"], c["player"]["name"], c["stage"])

for m in snooker.breaks.maximums(year=2026).items():
    print(m["date"], m["player"]["name"], "against", m["opponent"]["name"], "at the", m["event"]["name"])
```

### Live scores

```python
for m in snooker.matches.list(status="in_play").items():
    now = snooker.matches.live(m["id"])
    print(now["player_one"]["name"], now["player_one"]["score"], now["player_two"]["score"], now["player_two"]["name"])

feed = snooker.matches.live_events(types=["frame.won", "century.made"])
since = feed.meta["next_since"]                                 # pass it next time, and only what is new comes back
```

`meta["seconds_behind"]` says how old the scores are, and `meta["poll_seconds"]` how often it is worth asking.

### Results into pandas

```python
import pandas as pd

df = pd.json_normalize(list(snooker.matches.list(event_id="ev_80r2d1px", per_page=200).items()))
df.groupby("round")["frames_held"].mean()
```

## Every endpoint

Each endpoint links to its own page in the documentation, with every parameter. All of them answer on the free key, for the days it reads.

### Events and draws

| Call | Endpoint | What it gives |
|---|---|---|
| `events.list()` | [`GET /v1/events`](https://snookerapi.net/documentation/events) | Every tournament and championship, newest first |
| `events.get()` | [`GET /v1/events/{event_id}`](https://snookerapi.net/documentation/event) | One event, with its dates, venue, champion, final, prize fund and figures |
| `events.draw()` | [`GET /v1/events/{event_id}/draw`](https://snookerapi.net/documentation/event-draw) | The draw round by round, with each match's place, players, seeds and result, and the match its winner goes on to |
| `events.points()` | [`GET /v1/events/{event_id}/points`](https://snookerapi.net/documentation/event-points) | The world ranking points each player earned at a ranking event |
| `events.coverage()` | [`GET /v1/events/{event_id}/coverage`](https://snookerapi.net/documentation/event-coverage) | How many of an event's matches hold frame scores and breaks |
| `events.tours()` | [`GET /v1/tours`](https://snookerapi.net/documentation/tours) | Every tour, with how many events and matches it holds, and its first and last season |

### Matches, frames and live scores

| Call | Endpoint | What it gives |
|---|---|---|
| `matches.list()` | [`GET /v1/matches`](https://snookerapi.net/documentation/matches) | Results and draws, newest first |
| `matches.get()` | [`GET /v1/matches/{match_id}`](https://snookerapi.net/documentation/match) | One match, with its frames where they are known, and every change to it |
| `matches.breaks()` | [`GET /v1/matches/{match_id}/breaks`](https://snookerapi.net/documentation/match-breaks) | The breaks of 50 and over, frame by frame |
| `matches.yesterday()` | [`GET /v1/results/yesterday`](https://snookerapi.net/documentation/results-yesterday) | Every match finished yesterday, in UTC |
| `matches.live()` | [`GET /v1/matches/{match_id}/live`](https://snookerapi.net/documentation/match-live) | One match as it stands, with every frame known and its latest change |
| `matches.live_events()` | [`GET /v1/live/events`](https://snookerapi.net/documentation/live-events) | Every frame won, century and result in the events being played, oldest first |

### Players

| Call | Endpoint | What it gives |
|---|---|---|
| `players.list()` | [`GET /v1/players`](https://snookerapi.net/documentation/players) | Everyone who has played in an event held here |
| `players.get()` | [`GET /v1/players/{player_id}`](https://snookerapi.net/documentation/player) | A player's nationality, birth date, titles, highest ranking and matches won |
| `players.stats()` | [`GET /v1/players/{player_id}/stats`](https://snookerapi.net/documentation/player-stats) | A player season by season, newest first: matches, frames, deciding frames, finals, titles, centuries and highest break, with the totals |
| `players.head_to_head()` | [`GET /v1/head-to-head`](https://snookerapi.net/documentation/head-to-head) | Two players' meetings, newest first, with who won and the frames won by each |
| `players.leaders()` | [`GET /v1/stats/players`](https://snookerapi.net/documentation/stats-players) | Players ranked by one figure, for a season, tour, event or stage |

### World rankings

| Call | Endpoint | What it gives |
|---|---|---|
| `rankings.list()` | [`GET /v1/rankings`](https://snookerapi.net/documentation/rankings) | A world ranking list, position by position |

### Centuries and 147s

| Call | Endpoint | What it gives |
|---|---|---|
| `breaks.centuries()` | [`GET /v1/centuries`](https://snookerapi.net/documentation/centuries) | Every break of 100 or more, by event, player or season |
| `breaks.maximums()` | [`GET /v1/maximums`](https://snookerapi.net/documentation/maximums) | Every officially recognised 147, newest first, with the player, opponent and event |

### Yesterday, worked out

| Call | Endpoint | What it gives |
|---|---|---|
| `yesterday.summary()` | [`GET /v1/stats/yesterday`](https://snookerapi.net/documentation/stats-yesterday) | Matches, frames, deciding frames, whitewashes, centuries and the highest break |
| `yesterday.players()` | [`GET /v1/stats/yesterday/players`](https://snookerapi.net/documentation/stats-yesterday-players) | Every player who played: matches and frames won and lost, and centuries |
| `yesterday.deciders()` | [`GET /v1/stats/yesterday/deciders`](https://snookerapi.net/documentation/stats-yesterday-deciders) | The matches settled in the deciding frame |
| `yesterday.whitewashes()` | [`GET /v1/stats/yesterday/whitewashes`](https://snookerapi.net/documentation/stats-yesterday-whitewashes) | The matches won without losing a frame |
| `yesterday.upsets()` | [`GET /v1/stats/yesterday/upsets`](https://snookerapi.net/documentation/stats-yesterday-upsets) | The wins over a higher-ranked player, biggest gap first |
| `yesterday.top16()` | [`GET /v1/stats/yesterday/top16`](https://snookerapi.net/documentation/stats-yesterday-top16) | How the world's top 16 fared, with every result |
| `yesterday.nations()` | [`GET /v1/stats/yesterday/nations`](https://snookerapi.net/documentation/stats-yesterday-nations) | Matches, frames and centuries by nation |
| `yesterday.events()` | [`GET /v1/stats/yesterday/events`](https://snookerapi.net/documentation/stats-yesterday-events) | Matches, frames and centuries by event, and by round within each |
| `yesterday.scorelines()` | [`GET /v1/stats/yesterday/scorelines`](https://snookerapi.net/documentation/stats-yesterday-scorelines) | How often each scoreline came up, by match length |
| `yesterday.centuries()` | [`GET /v1/stats/yesterday/centuries`](https://snookerapi.net/documentation/stats-yesterday-centuries) | Every century break, highest first |

### Your key

| Call | Endpoint | What it gives |
|---|---|---|
| `account.usage()` | [`GET /v1/usage`](https://snookerapi.net/documentation/usage) | The plan, calls used today, the limits and the dates it covers |

## Paging

Lists come 50 rows a page, or up to 200 with `per_page`. `items()` walks all of them, fetching as it goes:

```python
for m in snooker.matches.list(player_id="pl_ra6m6b4g").items():          # every match
    ...
for m in snooker.matches.list(player_id="pl_ra6m6b4g").items(max=100):  # the last 100
    ...
for page in snooker.rankings.list("2025-26").pages():
    print(page.meta["page"], "of", page.meta["total_pages"])
```

Each page is one call.

## Async

`AsyncClient` has the same resources and calls:

```python
import asyncio
from snookerapi import AsyncClient

async def main():
    async with AsyncClient() as snooker:
        a, b = await asyncio.gather(snooker.players.get("pl_ra6m6b4g"), snooker.players.get("pl_w2c64qam"))
        print(a["name"], b["name"])
        page = await snooker.matches.yesterday()
        async for m in page.items():
            print(m["player_one"]["name"], m["player_one"]["score"], m["player_two"]["score"], m["player_two"]["name"])

asyncio.run(main())
```

## Errors

Every error extends `SnookerAPIError`. Those the API sends also carry `status`, `code` and `docs`, a link that explains it.

| Exception | When |
|---|---|
| `AuthenticationError` | No key, or one the API does not know |
| `UpgradeRequiredError` | The dates are in the archive, which paid plans read |
| `NotFoundError` | No such event, match or player |
| `GoneError` | The match was taken out of the record; `replaced_by` names the one in its place. It is a `NotFoundError` too |
| `ValidationError` | A parameter is missing, malformed or unknown; the message names it |
| `RateLimitError` | Too many calls this minute, and the retries ran out |
| `QuotaExceededError` | The day's or month's calls are spent |
| `ServerError` | Something went wrong on the API's side |
| `ConnectionError` | No answer came back |

```python
from snookerapi import NotFoundError, UpgradeRequiredError

try:
    match = snooker.matches.get("mt_fse5w2by")
except NotFoundError:
    print("No such match")
except UpgradeRequiredError as e:
    print(e, e.plan_needed)
```

The API's own list is on the [errors page](https://snookerapi.net/documentation/errors).

## Limits and retries

- Over the minute's limit, the client waits as long as the API asks, then tries again.
- Server errors and lost connections are tried twice more, with a growing wait.
- A spent quota, a bad request or a missing plan is raised at once.
- `snooker.last_rate_limit` holds the limits from the last answer, and `snooker.account.usage()` reads them in full without counting as a call.

The limits for each plan are on the [plans page](https://snookerapi.net/pricing).

## Settings

```python
Client(
    api_key=None,          # or SNOOKER_API_KEY
    timeout=30.0,          # seconds for one call
    max_retries=2,
    max_retry_delay=60.0,  # a longer wait is raised instead
    http_client=None,      # your own httpx.Client, for a proxy
)
```

Any path can also be asked for directly: `snooker.get("/v1/events/{event_id}/draw", {"event_id": "ev_80r2d1px"})`.

## Questions

**Is there a free snooker API?** Yes. A [free key](https://snookerapi.net/sign-up/) reads yesterday's results, today's matches and those ahead on every endpoint, with no card.

**Does it have live snooker scores?** Yes. `snooker.matches.live()` gives a match as it stands, and `snooker.matches.live_events()` each frame as it is won.

**Does it have frame scores and breaks?** Yes, for most recent professional matches: the points in every frame, and each break of 50 or more. Breaks below 50 are not held.

**How far back do results go?** To the first World Championship in 1927.

**Does it cover the women's and seniors' tours?** Yes, with `tour="women"` and `tour="seniors"`. Q School, the Q Tour and amateur championships are there too.

**Can an AI assistant use it?** Yes. The API has its own [MCP server](https://snookerapi.net/mcp-server) for Claude and other assistants.

**Something is wrong or missing.** For the data or your account, use the [support page](https://snookerapi.net/support). For this client, open an [issue](https://github.com/Snooker-API/python-sdk/issues).

## Licence

The code is MIT licensed, see [LICENSE](LICENSE). The data is under the [API's terms](https://snookerapi.net/terms/).
