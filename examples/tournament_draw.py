"""A tournament's draw, round by round, and how its winner got there. Needs a paid plan for a past event.

Run: SNOOKER_API_KEY=... python examples/tournament_draw.py ev_80r2d1px
"""

import sys

from snookerapi import Client, UpgradeRequiredError

event_id = sys.argv[1] if len(sys.argv) > 1 else "ev_80r2d1px"
with Client() as snooker:
    try:
        event = snooker.events.get(event_id)
        draw = snooker.events.draw(event_id)
    except UpgradeRequiredError as e:
        sys.exit(str(e))
    print(event["name"], event["venue"] or "")
    if event["winner"]:
        print(f"Won by {event['winner']['name']}, {event['final_score']}")
    for r in draw["draw"]:
        print(f"\n{r['round'].replace('_', ' ')}, best of {r['best_of']}")
        for m in r["matches"]:
            one, two = ((m[p] or {}).get("name") or "?" for p in ("player_one", "player_two"))
            print(f"  {one:>24} {m['score_one']!s:>3} - {m['score_two']!s:<3} {two}")
