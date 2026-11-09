"""Bounded HTTPS GET transport. Fixed official origin, no redirects, no secret logging."""
import json
import time
from urllib.request import Request, build_opener, HTTPRedirectHandler
from urllib.error import HTTPError, URLError
from .providers import BASE


class FeedError(Exception):
    pass


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


def fetch_imd(product, settings):
    if product not in ('current_wx', 'stationnowcast'):
        raise FeedError('configuration_error')
    # Fetch once per product, shared by all places. Never send credentials to arbitrary URLs.
    credential = (settings.scheme + ' ' if settings.scheme else '') + settings.token
    request = Request(BASE + product, headers={settings.header: credential, 'Accept': 'application/json'})
    return fetch_json(request, settings.timeout, settings.retries)


def fetch_json(request, timeout=5, retries=1):
    """Shared bounded JSON retrieval for adapters; caller owns fixed authorized URL."""
    for attempt in range(retries + 1):
        try:
            with build_opener(NoRedirect()).open(request, timeout=timeout) as response:
                body = response.read(2_000_001)
                if len(body) > 2_000_000:
                    raise FeedError('invalid_response')
                return json.loads(body)
        except HTTPError as exc:
            code = 'authentication_error' if exc.code in (401, 403) else 'rate_limited' if exc.code == 429 else 'upstream_error'
            # Never retry HTTP errors (including rate limits); next attempt is at next poll.
            raise FeedError(code) from None
        except (URLError, TimeoutError, OSError):
            if attempt == retries:
                raise FeedError('upstream_error') from None
            time.sleep(0.25)
        except (ValueError, UnicodeError):
            raise FeedError('invalid_response') from None
