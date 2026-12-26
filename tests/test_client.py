from __future__ import annotations

from datetime import date, datetime, timedelta, timezone

import httpx
import pytest

import snookerapi
from snookerapi import (
    APIError,
    AuthenticationError,
    ConnectionError,
    GoneError,
    NotFoundError,
    QuotaExceededError,
    RateLimitError,
    ServerError,
    SnookerAPIError,
    UpgradeRequiredError,
    ValidationError,
)


def test_sends_the_key_as_a_bearer_token_and_never_in_the_address(snooker, q):
    q.page({})
    snooker.account.usage()
    r = q.requests[0]
    assert r.headers["Authorization"] == "Bearer key_test"
    assert str(r.url) == "https://api.snookerapi.net/v1/usage"
    assert "key_test" not in repr(snooker)


def test_a_missing_key_is_refused_before_any_call(monkeypatch):
    monkeypatch.delenv("SNOOKER_API_KEY", raising=False)
    for key in (None, "", "  "):
        with pytest.raises(SnookerAPIError, match="free key"):
            snookerapi.Client(key)


def test_the_key_can_come_from_the_environment(monkeypatch):
    monkeypatch.setenv("SNOOKER_API_KEY", " key_env ")
    assert snookerapi.Client()._headers["Authorization"] == "Bearer key_env"


def test_values_are_sent_as_the_api_reads_them(snooker, q):
    q.page([])
    late = datetime(2026, 12, 21, 1, 0, tzinfo=timezone(timedelta(hours=7)))
    snooker.matches.list(date(2026, 12, 1), late, per_page=10)
    assert q.query() == {"from": "2026-12-01", "to": "2026-12-20", "per_page": "10"}
    q.page([])
    snooker.matches.live_events("le_1", types=["frame.won", "century.made"])
    assert (q.path(), q.query()) == ("/v1/live/events", {"since": "le_1", "types": "frame.won,century.made"})


def test_ids_are_escaped_and_required(snooker, q):
    q.page({})
    snooker.players.get("a/b c?")
    assert q.path() == "/v1/players/a%2Fb%20c%3F"
    with pytest.raises(ValueError, match="player_id is required"):
        snooker.players.get("")


def test_an_answer_behaves_like_its_data(snooker, q):
    q.json(200, {"data": {"name": "Mark Selby", "record": None}, "meta": {"plan": "Free"}},
           {"x-ratelimit-limit": "10", "x-ratelimit-remaining": "9", "x-ratelimit-reset": "12", "x-quota-remaining": "49"})
    p = snooker.players.get("pl_7g8hbdzt")
    assert p["name"] == "Mark Selby" and p.get("umpire", "-") == "-" and "name" in p
    assert p.rate_limit == snookerapi.RateLimit(10, 9, 12, 49) == snooker.last_rate_limit
    assert p.to_dict()["meta"] == {"plan": "Free"}
    assert list(p.items()) == []


def test_an_empty_meta_comes_as_a_list_and_is_read_as_nothing(snooker, q):
    q.json(200, {"data": {"id": "mt_1"}, "meta": []})
    m = snooker.matches.get("mt_1")
    assert m.meta == {} and not m.has_more
    assert m.rate_limit == snookerapi.RateLimit(None, None, None, None)


def test_items_walk_every_page_with_the_same_filters(snooker, q):
    q.page([1, 2], next_cursor="c_2")
    q.page([3], next_cursor=None)
    assert list(snooker.matches.list(tour="women").items()) == [1, 2, 3]
    assert q.query() == {"tour": "women", "cursor": "c_2"}


def test_a_page_number_is_dropped_once_a_cursor_takes_over(snooker, q):
    q.page([1], next_cursor="c_2")
    q.page([2])
    assert list(snooker.players.list("trump", page=3).items()) == [1, 2]
    assert q.query() == {"q": "trump", "cursor": "c_2"}


def test_a_path_keeps_its_ids_on_the_next_page(snooker, q):
    q.page([1], next_cursor="c_2")
    q.page([2])
    assert list(snooker.events.points("ev_1").items()) == [1, 2]
    assert (q.path(), q.query()) == ("/v1/events/ev_1/points", {"cursor": "c_2"})


def test_items_stop_at_max_without_fetching_more(snooker, q):
    q.page([1, 2, 3], next_cursor="c_2")
    assert list(snooker.matches.yesterday().items(max=3)) == [1, 2, 3]
    assert list(snookerapi.Response([1], {}, httpx.Response(200)).items(max=0)) == []
    assert len(q.requests) == 1


def test_a_list_that_only_counts_its_pages_is_walked_by_number(snooker, q):
    q.page([1], page=1, total_pages=2, next_page=2)
    q.page([2], page=2, total_pages=2, next_page=None)
    assert list(snooker.players.leaders("2025-26", sort="titles").items()) == [1, 2]
    assert q.query() == {"season": "2025-26", "sort": "titles", "page": "2"}


def test_the_last_page_ends_the_walk_whatever_the_page_numbers_say(snooker, q):
    q.page([1], next_cursor=None, page=1, next_page=2)
    assert list(snooker.matches.yesterday().items()) == [1] and len(q.requests) == 1


def test_head_to_head_gives_its_matches_and_keeps_its_totals(snooker, q):
    q.page({"meetings": 3, "wins_a": 2, "matches": [1, 2]}, next_cursor="c_2")
    q.page({"meetings": 3, "wins_a": 2, "matches": [3]}, next_cursor=None)
    h = snooker.players.head_to_head("pl_1", "pl_2")
    assert h["wins_a"] == 2 and list(h.items()) == [1, 2, 3]


def test_a_count_named_matches_is_not_taken_for_rows(snooker, q):
    q.page({"name": "2026 World Snooker Championship", "matches": 143})
    assert list(snooker.events.get("ev_1").items()) == []


def test_a_cursor_that_never_moves_cannot_loop_for_ever(snooker, q):
    for _ in range(3):
        q.page([], next_cursor="c_same")
    assert list(snooker.matches.list().items()) == []
    assert len(q.requests) == 2


@pytest.mark.parametrize("status,code,cls", [
    (400, "bad_request", ValidationError),
    (401, "unauthorized", AuthenticationError),
    (403, "upgrade_required", UpgradeRequiredError),
    (404, "not_found", NotFoundError),
    (405, "bad_request", APIError),
    (410, "gone", GoneError),
    (422, "unknown_parameter", ValidationError),
    (429, "quota_exceeded", QuotaExceededError),
])
def test_errors_become_exceptions_at_once(snooker, q, slept, status, code, cls):
    q.error(status, code, {"retry-after": "5"}, plan_needed="archive", replaced_by="mt_2")
    with pytest.raises(cls) as e:
        snooker.matches.get("mt_1")
    assert (type(e.value), e.value.status, e.value.code) == (cls, status, code)
    assert str(e.value) == "Said plainly." and e.value.docs.endswith("/errors")
    if isinstance(e.value, UpgradeRequiredError):
        assert e.value.plan_needed == "archive"
    if isinstance(e.value, GoneError):
        assert e.value.replaced_by == "mt_2" and isinstance(e.value, NotFoundError)
    assert slept == [] and len(q.requests) == 1


def test_an_error_page_that_is_not_json_is_still_an_error(snooker, q):
    q.answers = [httpx.Response(502, text="<html>") for _ in range(3)]
    with pytest.raises(ServerError):
        snooker.account.usage()
    q.answers = [httpx.Response(200, text="<html>")]
    with pytest.raises(APIError) as e:
        snooker.account.usage()
    assert e.value.code == "bad_response"


def test_the_minutes_limit_waits_as_long_as_the_api_says(snooker, q, slept):
    q.error(429, "rate_limited", {"retry-after": "7"})
    q.page([])
    snooker.matches.yesterday()
    assert slept == [7.0]


def test_a_wait_longer_than_allowed_is_raised_not_slept(snooker, q, slept):
    q.error(429, "rate_limited", {"retry-after": "3600"})
    with pytest.raises(RateLimitError) as e:
        snooker.matches.yesterday()
    assert e.value.retry_after == 3600 and slept == []


def test_server_errors_and_lost_connections_are_retried_then_raised(snooker, q, slept):
    q.error(503, "server_error")
    q.answers.append(httpx.ConnectError("reset"))
    q.page([5])
    assert snooker.matches.yesterday().data == [5] and len(slept) == 2
    q.answers = [httpx.ConnectError("down")] * 3
    with pytest.raises(ConnectionError):
        snooker.matches.yesterday()


def test_any_path_can_be_asked_for_directly(snooker, q):
    q.page({})
    snooker.get("v1/players/{player_id}/stats", {"player_id": "pl_1", "season": "2025-26"})
    assert (q.path(), q.query()) == ("/v1/players/pl_1/stats", {"season": "2025-26"})
