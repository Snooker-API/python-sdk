"""Every endpoint, grouped as resources. Each is written once and serves both clients: on
:class:`~snookerapi.Client` a call returns a :class:`~snookerapi.Response`, on :class:`~snookerapi.AsyncClient` an
awaitable :class:`~snookerapi.AsyncResponse`.

A free key opens every endpoint, for yesterday, today and the matches ahead. A paid plan opens the whole record from
1927: https://snookerapi.net/pricing

Ids never change: ``ev_`` is an event, ``mt_`` a match, ``pl_`` a player and ``cp_`` a competition. A season is written
``2025-26``. ``tour`` is ``professional``, ``women``, ``seniors``, ``q_school``, ``q_tour`` or ``amateur``. ``stage`` is
``main``, ``qualifying`` or ``pre_qualifying``. A page holds 50 rows, or up to 200 with ``per_page``.
"""

from __future__ import annotations

from datetime import date, datetime
from typing import Any, Generic, Optional, Sequence, TypeVar, Union

R = TypeVar("R")

Day = Union[str, date]
"""``YYYY-MM-DD``, or a date."""


class _Resource(Generic[R]):
    def __init__(self, client: Any) -> None:
        self._c = client

    def _get(self, path: str, /, **params: Any) -> R:
        # "from" is a word Python keeps for itself, so the methods say date_from and date_to.
        named = {{"date_from": "from", "date_to": "to"}.get(k, k): v for k, v in params.items()}
        return self._c.get(path, named)  # type: ignore[no-any-return]


class Events(_Resource[R]):
    """Tournaments and championships, their draws and their ranking points."""

    def list(self, season: Optional[str] = None, *, year: Optional[int] = None, tour: Optional[str] = None,
             competition_id: Optional[str] = None, q: Optional[str] = None, sort: Optional[str] = None,
             per_page: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/events``: every tournament and championship, newest first. ``year`` is the one an event started in, and
        ``q`` is words in its name. ``sort`` is ``newest``, ``century_breaks`` or ``highest_break``."""
        return self._get("/v1/events", season=season, year=year, tour=tour, competition_id=competition_id, q=q, sort=sort,
                         per_page=per_page, page=page, cursor=cursor)

    def get(self, event_id: str) -> R:
        """``GET /v1/events/{event_id}``: one event, with its dates, venue, champion, final, prize fund and figures."""
        return self._get("/v1/events/{event_id}", event_id=event_id)

    def draw(self, event_id: str, stage: Optional[str] = None) -> R:
        """``GET /v1/events/{event_id}/draw``: the draw round by round, with each match's place, players, seeds and result,
        and the match its winner goes on to. ``stage`` is ``main`` when left out."""
        return self._get("/v1/events/{event_id}/draw", event_id=event_id, stage=stage)

    def points(self, event_id: str, *, per_page: Optional[int] = None, page: Optional[int] = None,
               cursor: Optional[str] = None) -> R:
        """``GET /v1/events/{event_id}/points``: the world ranking points each player earned at a ranking event."""
        return self._get("/v1/events/{event_id}/points", event_id=event_id, per_page=per_page, page=page, cursor=cursor)

    def coverage(self, event_id: str) -> R:
        """``GET /v1/events/{event_id}/coverage``: how many of an event's matches hold frame scores and breaks."""
        return self._get("/v1/events/{event_id}/coverage", event_id=event_id)

    def tours(self) -> R:
        """``GET /v1/tours``: every tour, with how many events and matches it holds, and its first and last season."""
        return self._get("/v1/tours")


class Matches(_Resource[R]):
    """Results, frame scores, breaks and live scores."""

    def list(self, date_from: Optional[Day] = None, date_to: Optional[Day] = None, *, event_id: Optional[str] = None,
             player_id: Optional[str] = None, season: Optional[str] = None, tour: Optional[str] = None,
             stage: Optional[str] = None, round: Optional[str] = None, status: Optional[str] = None,  # noqa: A002
             changed_since: Union[str, date, datetime, None] = None, include_removed: Optional[bool] = None,
             per_page: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/matches``: results and draws, newest first. ``round`` is ``final``, ``semi_final``, ``last_16`` and so
        on. ``status`` is ``scheduled``, ``in_play``, ``finished``, ``drawn``, ``walkover``, ``incomplete`` or
        ``unrecorded``. ``changed_since`` gives only matches added or changed since a time in UTC, oldest change first,
        and ``include_removed`` lists the ones taken out since then in ``meta["removed"]``."""
        return self._get("/v1/matches", date_from=date_from, date_to=date_to, event_id=event_id, player_id=player_id,
                         season=season, tour=tour, stage=stage, round=round, status=status, changed_since=changed_since,
                         include_removed=include_removed, per_page=per_page, page=page, cursor=cursor)

    def get(self, match_id: str) -> R:
        """``GET /v1/matches/{match_id}``: one match, with its frames where they are known, and every change to it."""
        return self._get("/v1/matches/{match_id}", match_id=match_id)

    def breaks(self, match_id: str, min_points: Optional[int] = None) -> R:
        """``GET /v1/matches/{match_id}/breaks``: the breaks of 50 and over, frame by frame. ``min_points=100`` leaves the
        centuries."""
        return self._get("/v1/matches/{match_id}/breaks", match_id=match_id, min_points=min_points)

    def yesterday(self, *, per_page: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/results/yesterday``: every match finished yesterday, in UTC."""
        return self._get("/v1/results/yesterday", per_page=per_page, page=page, cursor=cursor)

    def live(self, match_id: str) -> R:
        """``GET /v1/matches/{match_id}/live``: one match as it stands, with every frame known and its latest change."""
        return self._get("/v1/matches/{match_id}/live", match_id=match_id)

    def live_events(self, since: Optional[str] = None, *, match_id: Optional[str] = None,
                    types: Union[str, Sequence[str], None] = None, per_page: Optional[int] = None) -> R:
        """``GET /v1/live/events``: every frame won, century and result in the events being played, oldest first. ``since``
        is the last ``le_`` id you had, and the last hour when left out. ``types`` is any of ``match.started``,
        ``frame.won``, ``match.finished`` and ``century.made``."""
        return self._get("/v1/live/events", since=since, match_id=match_id, types=types, per_page=per_page)


class Players(_Resource[R]):
    """Players: search, profiles, statistics, leaders and head to head."""

    def list(self, q: Optional[str] = None, *, country: Optional[str] = None, per_page: Optional[int] = None,
             page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/players``: everyone who has played in an event held here. ``q`` is words in the name."""
        return self._get("/v1/players", q=q, country=country, per_page=per_page, page=page, cursor=cursor)

    def get(self, player_id: str) -> R:
        """``GET /v1/players/{player_id}``: a player's nationality, birth date, titles, highest ranking and matches won."""
        return self._get("/v1/players/{player_id}", player_id=player_id)

    def stats(self, player_id: str, season: Optional[str] = None, *, tour: Optional[str] = None,
              event_id: Optional[str] = None, stage: Optional[str] = None, date_from: Optional[Day] = None,
              date_to: Optional[Day] = None) -> R:
        """``GET /v1/players/{player_id}/stats``: a player season by season, newest first: matches, frames, deciding frames,
        finals, titles, centuries and highest break, with the totals."""
        return self._get("/v1/players/{player_id}/stats", player_id=player_id, season=season, tour=tour, event_id=event_id,
                         stage=stage, date_from=date_from, date_to=date_to)

    def head_to_head(self, player_a: str, player_b: str, *, season: Optional[str] = None, date_from: Optional[Day] = None,
                     date_to: Optional[Day] = None, tour: Optional[str] = None, event_id: Optional[str] = None,
                     competition_id: Optional[str] = None, stage: Optional[str] = None,
                     round: Optional[str] = None, best_of: Optional[int] = None,  # noqa: A002
                     per_page: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/head-to-head``: two players' meetings, newest first, with who won and the frames won by each.
        ``best_of=19`` keeps to matches of that length."""
        return self._get("/v1/head-to-head", player_a=player_a, player_b=player_b, season=season, date_from=date_from,
                         date_to=date_to, tour=tour, event_id=event_id, competition_id=competition_id, stage=stage,
                         round=round, best_of=best_of, per_page=per_page, page=page, cursor=cursor)

    def leaders(self, season: Optional[str] = None, *, sort: Optional[str] = None, tour: Optional[str] = None,
                event_id: Optional[str] = None, stage: Optional[str] = None, min_matches: Optional[int] = None,
                per_page: Optional[int] = None, page: Optional[int] = None) -> R:
        """``GET /v1/stats/players``: players ranked by one figure, for a season, tour, event or stage. ``sort`` is ``won``,
        ``played``, ``win_rate``, ``frames_won``, ``frame_win_rate``, ``deciders_won``, ``finals``, ``titles``,
        ``century_breaks`` or ``highest_break``. Up to 50 a page."""
        return self._get("/v1/stats/players", season=season, sort=sort, tour=tour, event_id=event_id, stage=stage,
                         min_matches=min_matches, per_page=per_page, page=page)


class Rankings(_Resource[R]):
    """The world rankings."""

    def list(self, season: Optional[str] = None, list: Optional[str] = None, *, as_of: Optional[Day] = None,  # noqa: A002
             player_id: Optional[str] = None, per_page: Optional[int] = None, page: Optional[int] = None,
             cursor: Optional[str] = None) -> R:
        """``GET /v1/rankings``: a world ranking list, position by position. ``as_of`` gives the list in force on a day, and
        ``player_id`` one player's place in every list of the season. The newest list when left out."""
        return self._get("/v1/rankings", season=season, list=list, as_of=as_of, player_id=player_id, per_page=per_page,
                         page=page, cursor=cursor)


class Breaks(_Resource[R]):
    """Century breaks and 147s."""

    def centuries(self, season: Optional[str] = None, *, event_id: Optional[str] = None, player_id: Optional[str] = None,
                  stage: Optional[str] = None, min_points: Optional[int] = None, opponent_id: Optional[str] = None,
                  match_id: Optional[str] = None, round: Optional[str] = None,  # noqa: A002
                  date_from: Optional[Day] = None, date_to: Optional[Day] = None, per_page: Optional[int] = None,
                  page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/centuries``: every break of 100 or more, by event, match, player, opponent, season or dates."""
        return self._get("/v1/centuries", season=season, event_id=event_id, player_id=player_id, stage=stage,
                         min_points=min_points, opponent_id=opponent_id, match_id=match_id, round=round,
                         date_from=date_from, date_to=date_to, per_page=per_page, page=page, cursor=cursor)

    def maximums(self, season: Optional[str] = None, *, player_id: Optional[str] = None, year: Optional[int] = None,
                 per_page: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/maximums``: every officially recognised 147, newest first, with the player, opponent and event."""
        return self._get("/v1/maximums", season=season, player_id=player_id, year=year, per_page=per_page, page=page,
                         cursor=cursor)


class Yesterday(_Resource[R]):
    """Yesterday's play, in UTC, worked out."""

    def summary(self, *, event_id: Optional[str] = None, stage: Optional[str] = None) -> R:
        """``GET /v1/stats/yesterday``: matches, frames, deciding frames, whitewashes, centuries and the highest break."""
        return self._get("/v1/stats/yesterday", event_id=event_id, stage=stage)

    def players(self, *, event_id: Optional[str] = None, stage: Optional[str] = None, per_page: Optional[int] = None,
                page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/stats/yesterday/players``: every player who played: matches and frames won and lost, and centuries. Most wins first."""
        return self._get("/v1/stats/yesterday/players", event_id=event_id, stage=stage, per_page=per_page, page=page,
                         cursor=cursor)

    def deciders(self, *, event_id: Optional[str] = None, stage: Optional[str] = None, per_page: Optional[int] = None,
                 page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/stats/yesterday/deciders``: the matches settled in the deciding frame."""
        return self._get("/v1/stats/yesterday/deciders", event_id=event_id, stage=stage, per_page=per_page, page=page,
                         cursor=cursor)

    def whitewashes(self, *, event_id: Optional[str] = None, stage: Optional[str] = None, per_page: Optional[int] = None,
                    page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/stats/yesterday/whitewashes``: the matches won without losing a frame."""
        return self._get("/v1/stats/yesterday/whitewashes", event_id=event_id, stage=stage, per_page=per_page, page=page,
                         cursor=cursor)

    def upsets(self, *, event_id: Optional[str] = None, stage: Optional[str] = None, per_page: Optional[int] = None,
               page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/stats/yesterday/upsets``: the wins over a higher-ranked player, biggest gap first."""
        return self._get("/v1/stats/yesterday/upsets", event_id=event_id, stage=stage, per_page=per_page, page=page,
                         cursor=cursor)

    def top16(self, *, event_id: Optional[str] = None, stage: Optional[str] = None, per_page: Optional[int] = None,
              page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/stats/yesterday/top16``: how the world's top 16 fared, with every result."""
        return self._get("/v1/stats/yesterday/top16", event_id=event_id, stage=stage, per_page=per_page, page=page,
                         cursor=cursor)

    def nations(self, *, event_id: Optional[str] = None, stage: Optional[str] = None, per_page: Optional[int] = None,
                page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/stats/yesterday/nations``: matches, frames and centuries by nation."""
        return self._get("/v1/stats/yesterday/nations", event_id=event_id, stage=stage, per_page=per_page, page=page,
                         cursor=cursor)

    def events(self, *, event_id: Optional[str] = None, stage: Optional[str] = None, per_page: Optional[int] = None,
               page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/stats/yesterday/events``: matches, frames and centuries by event, and by round within each."""
        return self._get("/v1/stats/yesterday/events", event_id=event_id, stage=stage, per_page=per_page, page=page,
                         cursor=cursor)

    def scorelines(self, *, event_id: Optional[str] = None, stage: Optional[str] = None, per_page: Optional[int] = None,
                   page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/stats/yesterday/scorelines``: how often each scoreline came up, by match length."""
        return self._get("/v1/stats/yesterday/scorelines", event_id=event_id, stage=stage, per_page=per_page, page=page,
                         cursor=cursor)

    def centuries(self, *, event_id: Optional[str] = None, stage: Optional[str] = None, per_page: Optional[int] = None,
                  page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/stats/yesterday/centuries``: every century break, highest first."""
        return self._get("/v1/stats/yesterday/centuries", event_id=event_id, stage=stage, per_page=per_page, page=page,
                         cursor=cursor)

class Account(_Resource[R]):
    """Your key."""

    def usage(self) -> R:
        """``GET /v1/usage``: the plan, calls used today, the limits and the dates it covers. Not counted as a call."""
        return self._get("/v1/usage")
