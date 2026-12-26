"""Block requests that other websites make through the user's browser.

A server on 127.0.0.1 is still reachable from any page open in a browser on
this machine. Localhost callers are trusted, so such a page could send
instructions to an agent.
"""

import ipaddress
from collections.abc import Callable
from urllib.parse import urlsplit

from starlette.datastructures import Headers
from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Receive, Scope, Send

_SAFE_METHODS = {"GET", "HEAD", "OPTIONS"}


def _is_loopback(host: str | None) -> bool:
    if host == "localhost":
        return True
    try:
        return ipaddress.ip_address(host or "").is_loopback
    except ValueError:
        return False


def _hostname(netloc: str) -> str | None:
    try:
        return urlsplit(f"//{netloc}").hostname
    except ValueError:
        return None


class BrowserGuardMiddleware:
    """Reject cross-site writes and DNS rebinding with a 403.

    ``skips_auth`` gets whether the client address is loopback, and returns
    whether that caller needs no API key. A caller that needs one may use any
    ``Host``, so that a reverse proxy can forward the public host name.
    """

    def __init__(
        self, app: ASGIApp, skips_auth: Callable[[bool], bool] = lambda _: True
    ) -> None:
        self.app = app
        self.skips_auth = skips_auth

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] == "http" and (reason := self._reject_reason(scope)):
            response = JSONResponse({"detail": reason}, status_code=403)
            await response(scope, receive, send)
            return
        await self.app(scope, receive, send)

    def _reject_reason(self, scope: Scope) -> str | None:
        headers = Headers(scope=scope)
        host = headers.get("host", "")

        # DNS rebinding: a foreign name that resolves to 127.0.0.1. For local
        # connections Uvicorn replaces the client address with X-Forwarded-For,
        # which a page can set, so that header also counts as local.
        client = scope.get("client")
        loopback = client is not None and _is_loopback(client[0])
        if (
            (loopback or "x-forwarded-for" in headers)
            and not _is_loopback(_hostname(host))
            and self.skips_auth(loopback)
        ):
            return "Host not allowed"

        # Browsers send Origin with every cross-site write
        origin = headers.get("origin")
        if (
            origin is not None
            and scope["method"] not in _SAFE_METHODS
            and origin.partition("://")[2].lower() != host.lower()
        ):
            return "Cross-origin request not allowed"
        return None
