"""The official Python client for the Snooker API (https://snookerapi.net).

Snooker since 1927: events, draws, results with frame scores, live scores, players, world rankings, centuries and 147s.

>>> from snookerapi import Client
>>> snooker = Client("...")
>>> for match in snooker.matches.yesterday().items():
...     print(match["player_one"]["name"], match["player_one"]["score"], match["player_two"]["score"], match["player_two"]["name"])
"""

from ._client import BASE_URL, AsyncClient, Client
from ._errors import (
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
from ._response import AsyncResponse, RateLimit, Response
from ._version import __version__

__all__ = [
    "Client",
    "AsyncClient",
    "Response",
    "AsyncResponse",
    "RateLimit",
    "BASE_URL",
    "SnookerAPIError",
    "ConnectionError",
    "APIError",
    "AuthenticationError",
    "UpgradeRequiredError",
    "NotFoundError",
    "GoneError",
    "ValidationError",
    "RateLimitError",
    "QuotaExceededError",
    "ServerError",
    "__version__",
]
