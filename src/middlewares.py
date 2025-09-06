from starlette.middleware.base import BaseHTTPMiddleware

class AccessLoggerHTTPMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        # TODO
        return await super().dispatch(request, call_next) 