"""Two players' record against each other. Needs a paid plan.

Run: SNOOKER_API_KEY=... python examples/head_to_head.py "Wu Yize" "Shaun Murphy"
"""

import sys

from snookerapi import Client, UpgradeRequiredError


def find(snooker: Client, name: str) -> dict:
    return next(iter(snooker.players.list(name)), None) or sys.exit(f"No player found for {name}")


names = sys.argv[1:3] if len(sys.argv) > 2 else ["Wu Yize", "Shaun Murphy"]
with Client() as snooker:
    a, b = (find(snooker, n) for n in names)
    try:
        h = snooker.players.head_to_head(a["id"], b["id"])
    except UpgradeRequiredError as e:
        sys.exit(str(e))
    print(f"{a['name']} {h['wins_a']} - {h['wins_b']} {b['name']} in {h['meetings']} matches, frames {h['frames_a']} - {h['frames_b']}\n")
    for m in h.items():
        one, two = m["player_one"], m["player_two"]
        print(f"{m['date'] or '':<10}  {one['name']:>20} {one['score']!s:>3} - {two['score']!s:<3} {two['name']:<20} {m['event']['name']}")
