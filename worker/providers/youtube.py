"""YouTube trending via the Data API v3."""
import requests

API_URL = "https://www.googleapis.com/youtube/v3/videos"


def fetch_youtube(api_key: str, region: str = "US", max_results: int = 20) -> list[dict]:
    if not api_key:
        return []
    try:
        resp = requests.get(
            API_URL,
            params={
                "part": "snippet,statistics",
                "chart": "mostPopular",
                "regionCode": region,
                "maxResults": max_results,
                "key": api_key,
            },
            timeout=10,
        )
        resp.raise_for_status()
        data = resp.json()
        result = []
        for i, item in enumerate(data.get("items", [])):
            snippet = item.get("snippet", {})
            stats = item.get("statistics", {})
            view_count = int(stats.get("viewCount", 0))
            result.append({
                "rank": i + 1,
                "title": snippet.get("title", ""),
                "url": f"https://www.youtube.com/watch?v={item.get('id', '')}",
                "heat": f"{view_count:,}" if view_count else "",
                "channel": snippet.get("channelTitle", ""),
            })
        return result
    except Exception as exc:
        print(f"[youtube] {exc}")
        return []
