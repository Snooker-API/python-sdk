"""Yesterday's snooker results, and the matches still to come. Works on the free key.

Run: SNOOKER_API_KEY=... python examples/quickstart.py
"""

from datetime import datetime, timezone

from snookerapi import Client


def line(m: dict) -> str:
    one, two = m["player_one"], m["player_two"]
    score = "v" if m["status"] == "scheduled" else f"{one['score']} - {two['score']}"
    return f"  {one['name'] or '?':>24}  {score:^7}  {two['name'] or '?':<24} {m['event']['name']}"


with Client() as snooker:
    print("Yesterday")
    for m in snooker.matches.yesterday().items():
        print(line(m))
    print("\nTo come")
    for m in snooker.matches.list(datetime.now(timezone.utc).date(), status="scheduled").items():
        print(line(m))
