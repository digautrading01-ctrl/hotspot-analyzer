"""
Core aggregation logic: fetch trending data from all configured providers
and persist a snapshot per platform to the database.
"""
from datetime import datetime, timezone
from flask import Flask
from db import db
from models import TrendingSnapshot


def run_aggregation(app: Flask) -> None:
    from worker.providers.sixtys import fetch_platform as fetch_sixtys
    from worker.providers.dailyhot import fetch_platform as fetch_dailyhot
    from worker.providers.bilibili import fetch_bilibili
    from worker.providers.youtube import fetch_youtube

    with app.app_context():
        provider: str = app.config.get("HOTLIST_PROVIDER", "60s")
        sixtys_base: str = app.config.get("SIXTYS_BASE_URL", "https://60s.viki.moe/v2")
        dailyhot_base: str = app.config.get("DAILYHOT_BASE_URL", "http://localhost:6688")
        youtube_key: str = app.config.get("YOUTUBE_API_KEY", "")
        youtube_region: str = app.config.get("YOUTUBE_REGION", "US")

        now = datetime.now(timezone.utc)

        # Platforms available from either provider
        text_platforms = ["weibo", "zhihu", "douyin", "toutiao"]
        if provider == "dailyhot":
            text_platforms.append("bilibili")

        for platform in text_platforms:
            try:
                if provider == "dailyhot":
                    items = fetch_dailyhot(platform, dailyhot_base)
                else:
                    items = fetch_sixtys(platform, sixtys_base)

                if items:
                    snap = TrendingSnapshot(platform=platform, fetched_at=now)
                    snap.items = items
                    db.session.add(snap)
                    print(f"[aggregator] {platform}: {len(items)} items")
                else:
                    print(f"[aggregator] {platform}: no items returned")
            except Exception as exc:
                print(f"[aggregator] {platform}: {exc}")

        # Bilibili via official API when not using dailyhot
        if provider != "dailyhot":
            try:
                items = fetch_bilibili()
                if items:
                    snap = TrendingSnapshot(platform="bilibili", fetched_at=now)
                    snap.items = items
                    db.session.add(snap)
                    print(f"[aggregator] bilibili: {len(items)} items")
            except Exception as exc:
                print(f"[aggregator] bilibili: {exc}")

        # YouTube (only when API key is configured)
        if youtube_key:
            try:
                items = fetch_youtube(youtube_key, youtube_region)
                if items:
                    snap = TrendingSnapshot(platform="youtube", fetched_at=now)
                    snap.items = items
                    db.session.add(snap)
                    print(f"[aggregator] youtube: {len(items)} items")
            except Exception as exc:
                print(f"[aggregator] youtube: {exc}")

        db.session.commit()
        print(f"[aggregator] Done — {now.isoformat()}")
