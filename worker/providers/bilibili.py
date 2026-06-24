"""Bilibili popular videos via the official API."""
import requests

API_URL = "https://api.bilibili.com/x/web-interface/popular"


def fetch_bilibili(page_size: int = 20) -> list[dict]:
    try:
        resp = requests.get(
            API_URL,
            params={"ps": page_size, "pn": 1},
            headers={
                "User-Agent": "Mozilla/5.0 (compatible; hotspot-analyzer/1.0)",
                "Referer": "https://www.bilibili.com/",
            },
            timeout=10,
        )
        resp.raise_for_status()
        data = resp.json()
        videos = data.get("data", {}).get("list", [])
        result = []
        for i, v in enumerate(videos):
            view = v.get("stat", {}).get("view", 0)
            bvid = v.get("bvid", "")
            result.append({
                "rank": i + 1,
                "title": v.get("title", ""),
                "url": v.get("short_link_v2") or f"https://www.bilibili.com/video/{bvid}",
                "heat": f"{view:,}" if view else "",
            })
        return result
    except Exception as exc:
        print(f"[bilibili] {exc}")
        return []
