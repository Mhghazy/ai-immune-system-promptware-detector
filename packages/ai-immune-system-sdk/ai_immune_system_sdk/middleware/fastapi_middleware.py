import json
from ..client import ImmuneClient

try:
    from starlette.middleware.base import BaseHTTPMiddleware
    from starlette.responses import JSONResponse
    from starlette.requests import Request
except ImportError:
    BaseHTTPMiddleware = object
    JSONResponse = None
    Request = None

class FastAPIMimmuneMiddleware(BaseHTTPMiddleware):
    """
    FastAPI middleware to scan prompt inputs in HTTP POST request bodies.
    """
    def __init__(self, app, db_path: str = None):
        super().__init__(app)
        self.immune = ImmuneClient(db_path=db_path)

    async def dispatch(self, request: Request, call_next):
        if request.method == "POST":
            try:
                body_bytes = await request.body()
                if body_bytes:
                    payload = json.loads(body_bytes)
                    prompt = payload.get("prompt") or payload.get("input") or payload.get("message")
                    if isinstance(prompt, str) and prompt:
                        res = self.immune.scan(prompt)
                        if res.threat_score >= 0.7:
                            return JSONResponse(
                                status_code=403,
                                content={
                                    "error": "Security Threat Intercepted by AI Immune System",
                                    "layer": res.layer_resolved.value,
                                    "action": res.action.value,
                                    "threat_score": res.threat_score
                                }
                            )
            except Exception:
                pass
        return await call_next(request)
