"""
60s API provider (vikiboss/60s public API).
Platforms: weibo, zhihu, douyin, toutiao
"""
from typing import Any
import requests

ENDPOINTS: dict[str, str] = {
    "weibo":   "/weibo",
    "zhihu":   "/zhihu",
    "douyin":  "/douyin",
    "toutiao": "/toutiao",
}


def _extract_list(data: Any) -> list:
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        for key in ("list", "data", "items", "news", "hotlist", "result", "cards"):
            val = data.get(key)
            if isinstance(val, list):
                return val
            if isinstance(val, dict):
                nested = _extract_list(val)
                if nested:
                    return nested
    return []


def _normalize(item: dict, rank: int) -> dict:
    title = (
        item.get("title")
        or item.get("name")
        or item.get("word")
        or item.get("text")
        or ""
    )
    url = item.get("url") or item.get("link") or item.get("mobileUrl") or ""
    heat_raw = (
        item.get("hot")
        or item.get("heat")
        or item.get("score")
        or item.get("view")
        or ""
    )
    return {
        "rank": rank + 1,
        "title": str(title).strip(),
        "url": str(url),
        "heat": str(heat_raw) if heat_raw else "",
    }


def fetch_platform(platform: str, base_url: str) -> list[dict]:
    endpoint = ENDPOINTS.get(platform)
    if not endpoint:
        return []
    try:
        resp = requests.get(
            f"{base_url}{endpoint}",
            timeout=10,
            headers={"User-Agent": "hotspot-analyzer/1.0"},
        )
        resp.raise_for_status()
        data = resp.json()
        raw = _extract_list(data)
        return [_normalize(item, i) for i, item in enumerate(raw[:50]) if isinstance(item, dict)]
    except Exception as exc:
        print(f"[sixtys] {platform}: {exc}")
        return []
