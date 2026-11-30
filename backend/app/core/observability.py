import logging, time, uuid
from collections import defaultdict, deque
from fastapi import Request
from fastapi.responses import JSONResponse

logger = logging.getLogger("project_intelligence.trace")
_requests = defaultdict(deque)

async def observability_middleware(request: Request, call_next):
    request_id = request.headers.get("x-request-id", str(uuid.uuid4())); start = time.perf_counter(); request.state.request_id = request_id
    settings = request.app.state.settings
    bucket = _requests[request.client.host if request.client else "unknown"]; now = time.time()
    while bucket and bucket[0] < now - 60: bucket.popleft()
    if len(bucket) >= settings.rate_limit_per_minute: return JSONResponse({"error": "rate limit exceeded", "request_id": request_id}, status_code=429)
    bucket.append(now)
    if settings.api_auth_token and request.url.path.startswith("/api") and request.headers.get("authorization") != f"Bearer {settings.api_auth_token}": return JSONResponse({"error": "unauthorized", "request_id": request_id}, status_code=401)
    response = await call_next(request); response.headers["X-Request-ID"] = request_id; response.headers["X-Content-Type-Options"] = "nosniff"; response.headers["X-Frame-Options"] = "DENY"
    logger.info("request_completed request_id=%s method=%s path=%s status=%s duration_ms=%.2f", request_id, request.method, request.url.path, response.status_code, (time.perf_counter()-start)*1000)
    return response
