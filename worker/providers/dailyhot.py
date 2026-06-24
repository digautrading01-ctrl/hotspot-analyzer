"""
DailyHotApi provider (imsyy/DailyHotApi, self-hosted).
Supports 40+ platforms via a unified REST API.
"""
import requests

ENDPOINTS: dict[str, str] = {
    "weibo":    "/weibo",
    "zhihu":    "/zhihu",
    "douyin":   "/douyin",
    "toutiao":  "/toutiao",
    "bilibili": "/bilibili",
    "baidu":    "/baidu",
}


def _normalize(item: dict, rank: int) -> dict:
    title = item.get("title") or item.get("name") or ""
    url = item.get("url") or item.get("mobileUrl") or ""
    heat_raw = item.get("hot") or item.get("score") or item.get("heat") or ""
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
        resp = requests.get(f"{base_url}{endpoint}", timeout=10)
        resp.raise_for_status()
        data = resp.json()
        raw = data.get("data", []) if isinstance(data, dict) else []
        return [_normalize(item, i) for i, item in enumerate(raw[:50]) if isinstance(item, dict)]
    except Exception as exc:
        print(f"[dailyhot] {platform}: {exc}")
        return []
