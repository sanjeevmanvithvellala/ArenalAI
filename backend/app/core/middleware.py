import time
import logging
from collections import defaultdict
from fastapi import Request, Response, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.types import ASGIApp

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("ArenalAI.api")

class MonitoringMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start_time = time.time()
        
        # Log request basic info
        method = request.method
        url = request.url.path
        client_ip = request.client.host if request.client else "unknown"
        
        logger.info(f"Incoming Request: {method} {url} from {client_ip}")
        
        response = await call_next(request)
        
        process_time = time.time() - start_time
        response.headers["X-Process-Time"] = str(process_time)
        response.headers["X-Request-Trace-IP"] = client_ip
        
        logger.info(f"Response: {response.status_code} for {method} {url} (processed in {process_time:.4f}s)")
        
        return response

class RateLimitMiddleware(BaseHTTPMiddleware):
    def __init__(self, app: ASGIApp, limit_per_minute: int = 120):
        super().__init__(app)
        self.limit = limit_per_minute
        self.request_counts = defaultdict(list)

    async def dispatch(self, request: Request, call_next):
        client_ip = request.client.host if request.client else "127.0.0.1"
        now = time.time()
        
        # Filter request timestamps in the last 60 seconds
        self.request_counts[client_ip] = [t for t in self.request_counts[client_ip] if now - t < 60]
        
        if len(self.request_counts[client_ip]) >= self.limit:
            logger.warning(f"Rate limit exceeded for client: {client_ip}")
            return Response(
                content="Rate limit exceeded. Maximum 120 requests per minute.",
                status_code=status.HTTP_429_TOO_MANY_REQUESTS
            )
            
        self.request_counts[client_ip].append(now)
        return await call_next(request)
