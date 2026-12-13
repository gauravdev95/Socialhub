"""Official platform adapters (YouTube, Meta Instagram/Facebook, X).

All adapters are real provider code — no mocks, no browser automation, no
scraping. They are only *invoked* with a connected account; without
credentials they raise NotConfigured and routers translate that to an
honest HTTP 501. No live verification has been run (credentials absent).
"""
from app.integrations import youtube, meta, x

__all__ = ["youtube", "meta", "x"]
