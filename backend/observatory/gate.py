"""Feature admission independent of frontend routing."""

import os
from starlette.responses import JSONResponse
from backend.intelmap.gateway import providers

ROUTES = {"assistant": "assistant", "intelmap": "intelmap", "research": "research"}


def features():
    approved = set(os.environ.get("SIGNAL_FEATURES", "").split(","))
    return [
        f
        for f in (
            "overview",
            "research",
            "intelmap",
            "assistant",
            "forecasting",
            "markets",
            "countries",
        )
        if f in approved
        and (
            f not in ("assistant", "intelmap")
            or providers("assistant" if f == "assistant" else "prediction")
        )
    ]


class FeatureGate:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http" and os.getenv("SIGNAL_COLLECTOR_URL"):
            path = scope["path"].rstrip("/")
            parts = path.split("/")
            feature = None
            if path in ("/api/intelmap/evaluate", "/api/intelmap/track"):
                feature = "forecasting"
            elif path in ("/api/workspace/study", "/api/workspace/markets"):
                feature = "markets"
            elif path == "/api/workspace/archive":
                feature = "overview"
            elif path.startswith("/api/intelligence/countries"):
                feature = "intelmap" if path.endswith("/analysis") else "countries"
            elif path == "/api/intelmap/workflows/tick":
                pass
            elif len(parts) > 2 and parts[1] == "api":
                feature = ROUTES.get(parts[2])
            if feature and feature not in features():
                return await JSONResponse(
                    {"detail": "Feature not enabled or required provider unavailable."},
                    status_code=503,
                )(scope, receive, send)
        await self.app(scope, receive, send)
