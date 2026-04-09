from fastapi import Request, status
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
import time
import logging

logger = logging.getLogger(__name__)

class GlobalExceptionMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        try:
            # Measure time and log request lifecycle
            start_time = time.time()
            
            response = await call_next(request)
            
            process_time = time.time() - start_time
            logger.info(f"Method: {request.method} Path: {request.url.path} Time: {process_time:.4f}s Status: {response.status_code}")
            
            return response
            
        except Exception as exc:
            # Try-Catch Logic: Prevent naked python crashes from leaking to the frontend app
            logger.error(f"FATAL SYSTEM ERROR: {request.method} {request.url.path} Failed. Error: {str(exc)}")
            return JSONResponse(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                content={
                    "error": "Internal System Failure",
                    "detail": "An unexpected error occurred. Please contact support.",
                }
            )
