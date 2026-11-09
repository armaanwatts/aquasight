"""ASGI request boundaries and minimal structured logs; no bodies, queries or secrets."""
import json
import logging
import time
import uuid
from starlette.responses import JSONResponse

log = logging.getLogger('aquasight.http')
MAX_BODY = 16384
HEADERS = {
    'x-content-type-options': 'nosniff',
    'referrer-policy': 'strict-origin-when-cross-origin',
    'x-frame-options': 'DENY',
    'permissions-policy': 'camera=(), microphone=(), geolocation=()',
    'content-security-policy': "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'",
}


class SecurityBoundary:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope['type'] != 'http':
            return await self.app(scope, receive, send)
        request_id, start, status = uuid.uuid4().hex, time.monotonic(), 500
        response_started = False

        async def secured_send(message):
            nonlocal status, response_started
            if message['type'] == 'http.response.start':
                response_started = True
                status = message['status']
                original = list(message.get('headers', []))
                headers = {}
                for key, value in HEADERS.items():
                    headers[key.encode()] = value.encode()
                headers[b'x-request-id'] = request_id.encode()
                if scope.get('scheme') == 'https':
                    headers[b'strict-transport-security'] = b'max-age=31536000'
                if scope['path'].startswith(('/api/', '/health')) or scope['path'] == '/sw.js':
                    headers[b'cache-control'] = b'no-store'
                elif 'text/html' in dict(original).get(b'content-type', b'').decode():
                    headers[b'cache-control'] = b'no-cache'
                # Set-Cookie is repeatable: never collapse response headers into a dict.
                message['headers'] = [(k, v) for k, v in original if k not in headers] + list(headers.items())
            await send(message)

        try:
            # Buffer bounded bodies before parsing, including chunked requests without Content-Length.
            messages, size = [], 0
            if scope['method'] in ('POST', 'PUT', 'PATCH', 'DELETE'):
                while True:
                    message = await receive()
                    if message['type'] == 'http.disconnect':
                        return
                    size += len(message.get('body', b''))
                    if size > MAX_BODY:
                        return await JSONResponse({'detail': 'Request body exceeds 16 KiB'}, status_code=413)(scope, receive, secured_send)
                    messages.append(message)
                    if not message.get('more_body', False):
                        break

            async def bounded_receive():
                return messages.pop(0) if messages else await receive()

            await self.app(scope, bounded_receive, secured_send)
        except Exception:
            if response_started:
                raise
            log.error(json.dumps({'event': 'http_error', 'request_id': request_id, 'outcome': 'internal_error'}))
            await JSONResponse({'detail': 'The service could not complete this request', 'request_id': request_id},
                               status_code=500)(scope, receive, secured_send)
        finally:
            route = scope.get('route')
            log.info(json.dumps({'event': 'http_request', 'request_id': request_id,
                                 'method': scope['method'], 'route': getattr(route, 'path', 'unmatched'),
                                 'status': status, 'elapsed_ms': round((time.monotonic() - start) * 1000)}))
