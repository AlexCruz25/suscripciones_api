from starlette.middleware.base import BaseHTTPMiddleware
from fastapi import requests
import logging

class LogginMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        logging.info(f"Llamada a {request.method} {request.url.path}")
        response=await call_next(request)
        logging.info(f"Respuesta: {response.status_code}")
        return response