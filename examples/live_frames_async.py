"""Every frame won and century made, as it is reported. Needs a plan that covers the day.

Run: SNOOKER_API_KEY=... python examples/live_frames_async.py
"""

import asyncio

from snookerapi import AsyncClient


async def main() -> None:
    since = None
    async with AsyncClient() as snooker:
        while True:
            feed = await snooker.matches.live_events(since, types=["frame.won", "century.made", "match.finished"])
            for event in feed:
                print(event)
            since = feed.meta.get("next_since") or since
            if not feed.meta.get("more"):
                await asyncio.sleep(feed.meta.get("poll_seconds") or 300)          # the API says how often it looks


try:
    asyncio.run(main())
except KeyboardInterrupt:
    pass
