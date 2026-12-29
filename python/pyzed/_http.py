"""``urlopen`` for requests that carry credentials or an address somebody else chose.

``urllib.request.urlopen`` sends every header again to wherever a redirect points, so an ``Authorization``
or ``x-api-key`` header reaches a host the key is not for; and it opens ``file:`` and ``ftp:`` addresses as
well. :func:`urlopen` only speaks http and https, and a redirect to another site carries none of the
headers that could be a credential.
"""

from __future__ import annotations

import functools
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Optional, Tuple, Union

#: The headers that go along with a redirect to another site; any other may be a credential.
_HARMLESS = {"accept", "accept-encoding", "accept-language", "range", "user-agent"}


def is_web(url: str) -> bool:
    """Whether ``url`` is an http or https address with a host."""
    try:
        parts = urllib.parse.urlsplit(url)
        return parts.scheme.lower() in ("http", "https") and bool(parts.hostname)
    except ValueError:  # a malformed host
        return False


def _origin(url: str) -> Tuple[str, str, Optional[int]]:
    parts = urllib.parse.urlsplit(url)
    scheme = parts.scheme.lower()
    return scheme, (parts.hostname or "").lower(), parts.port or {"http": 80, "https": 443}.get(scheme)


def same_site(old: str, new: str) -> bool:
    """Whether a credential for ``old`` may go to ``new``: the same origin, or its https version."""
    before, after = _origin(old), _origin(new)
    return before == after or (before[1] == after[1] and before[::2] == ("http", 80) and after[::2] == ("https", 443))


class _Redirects(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req: Any, fp: Any, code: int, msg: str, headers: Any,
                         newurl: str) -> Optional[urllib.request.Request]:
        if not is_web(newurl):
            raise urllib.error.HTTPError(req.full_url, code, "Redirected to an address that is not http or https",
                                         headers, fp)
        request = super().redirect_request(req, fp, code, msg, headers, newurl)
        if request is not None and not same_site(req.full_url, newurl):
            request.headers = {k: v for k, v in request.headers.items() if k.lower() in _HARMLESS}
        return request


class _NoRedirects(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args: Any, **kwargs: Any) -> None:
        return None  # the redirect itself is the answer: an HTTPError


@functools.lru_cache(maxsize=None)
def _opener(redirects: bool, proxies: bool) -> urllib.request.OpenerDirector:
    handlers: list = [_Redirects if redirects else _NoRedirects]
    if not proxies:
        handlers.append(urllib.request.ProxyHandler({}))
    return urllib.request.build_opener(*handlers)


def urlopen(request: Union[str, urllib.request.Request], timeout: Optional[float] = None, *, redirects: bool = True,
            proxies: bool = True) -> Any:
    """``urllib.request.urlopen`` for http and https only, keeping credentials on their site.

    ``redirects=False`` answers a redirect with an ``HTTPError``; ``proxies=False`` ignores the system's
    proxies (for an address of the local network)."""
    url = request if isinstance(request, str) else request.full_url
    if not is_web(url):
        raise urllib.error.URLError("only http and https addresses can be opened")
    return _opener(redirects, proxies).open(request, timeout=timeout)
