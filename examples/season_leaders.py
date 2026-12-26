"""Who made the most centuries, or won the most titles, in a season. Needs a paid plan for a past season.

Run: SNOOKER_API_KEY=... python examples/season_leaders.py 2025-26 century_breaks
"""

import sys

from snookerapi import Client, UpgradeRequiredError

season, sort = (sys.argv[1], sys.argv[2]) if len(sys.argv) > 2 else ("2025-26", "century_breaks")
with Client() as snooker:
    try:
        table = snooker.players.leaders(season, sort=sort, tour="professional", per_page=20)
    except UpgradeRequiredError as e:
        sys.exit(str(e))
    print(f"{season}, by {sort.replace('_', ' ')}\n")
    for row in table:
        s = row["statistics"]
        print(f"{row['rank']:>3}  {row['player']['name']:<26} {s[sort]!s:>6}   won {s['won']} of {s['played']}, highest break {s['highest_break']}")
