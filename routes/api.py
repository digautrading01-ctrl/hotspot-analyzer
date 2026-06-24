import hashlib
import json
from flask import Blueprint, request, jsonify, current_app
from db import db
from models import TrendingSnapshot, AnalysisCache

api_bp = Blueprint("api", __name__)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _latest_snapshots() -> list[TrendingSnapshot]:
    """Return the most recent snapshot for every platform."""
    subq = (
        db.session.query(
            TrendingSnapshot.platform,
            db.func.max(TrendingSnapshot.fetched_at).label("max_at"),
        )
        .group_by(TrendingSnapshot.platform)
        .subquery()
    )
    return (
        db.session.query(TrendingSnapshot)
        .join(
            subq,
            (TrendingSnapshot.platform == subq.c.platform)
            & (TrendingSnapshot.fetched_at == subq.c.max_at),
        )
        .all()
    )


def _build_prompt(analysis_type: str, language: str, platforms_data: dict) -> str:
    lang_instr = "Respond in English." if language == "en" else "请用中文回答。"

    lines = []
    for platform, items in platforms_data.items():
        lines.append(f"\n[{platform.upper()}]")
        for item in items[:15]:
            heat = f" ({item.get('heat')})" if item.get("heat") else ""
            lines.append(f"  {item.get('rank', '')}. {item.get('title', '')}{heat}")
    data_str = "\n".join(lines)

    prompts = {
        "summary": f"""{lang_instr}
Analyze these real-time trending topics from multiple platforms and provide a concise summary for each platform.
{data_str}

Return ONLY valid JSON (no markdown fences):
{{
  "platforms": [
    {{"platform": "weibo", "display": "Weibo", "summary": "...", "top_topics": ["...", "..."]}}
  ],
  "overall": "Brief overall summary"
}}""",

        "categories": f"""{lang_instr}
Categorize the trending topics across these platforms into thematic groups.
{data_str}

Return ONLY valid JSON (no markdown fences):
{{
  "categories": [
    {{
      "name": "...",
      "description": "...",
      "count": 5,
      "topics": [{{"title": "...", "platform": "..."}}],
      "platforms_involved": ["weibo", "zhihu"]
    }}
  ]
}}""",

        "compare": f"""{lang_instr}
Compare what is trending across these platforms. Identify overlapping topics and platform-specific trends.
{data_str}

Return ONLY valid JSON (no markdown fences):
{{
  "cross_platform": [{{"topic": "...", "platforms": ["weibo", "zhihu"], "significance": "..."}}],
  "platform_unique": [{{"platform": "weibo", "unique_topics": ["..."], "reason": "..."}}],
  "insights": "..."
}}""",

        "trends": f"""{lang_instr}
Identify emerging trends and provide insights about these current trending topics.
{data_str}

Return ONLY valid JSON (no markdown fences):
{{
  "hot_right_now": [{{"topic": "...", "platform": "...", "why": "..."}}],
  "emerging": [{{"topic": "...", "signal": "..."}}],
  "sentiment": "...",
  "insights": ["...", "..."]
}}""",
    }
    return prompts.get(analysis_type, prompts["summary"])


def _call_claude(api_key: str, model: str, analysis_type: str, language: str, platforms_data: dict) -> dict:
    import anthropic

    client = anthropic.Anthropic(api_key=api_key)
    prompt = _build_prompt(analysis_type, language, platforms_data)

    message = client.messages.create(
        model=model,
        max_tokens=4096,
        system=(
            "You are an expert media analyst specialising in social media trends. "
            "Always respond with valid JSON only — no extra text, no markdown code blocks."
        ),
        messages=[{"role": "user", "content": prompt}],
    )

    text = message.content[0].text.strip()
    # Strip accidental markdown fences
    if text.startswith("```"):
        text = text.split("```")[1]
        if text.startswith("json"):
            text = text[4:]
        text = text.strip()

    return json.loads(text)


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

@api_bp.route("/trending")
def get_trending():
    """Return the latest snapshot for each platform."""
    snapshots = _latest_snapshots()
    return jsonify([s.to_dict() for s in snapshots])


@api_bp.route("/aggregate", methods=["POST"])
def aggregate():
    """Trigger a data fetch. Optionally protected by AGGREGATE_TOKEN."""
    token = current_app.config.get("AGGREGATE_TOKEN", "")
    if token:
        provided = request.args.get("token", "") or (
            request.get_json(silent=True) or {}
        ).get("token", "")
        if provided != token:
            return jsonify({"error": "Unauthorized"}), 401

    try:
        from worker.aggregator import run_aggregation
        run_aggregation(current_app._get_current_object())
        return jsonify({"ok": True})
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@api_bp.route("/analyze", methods=["POST"])
def analyze():
    """BYOK AI analysis. The caller-supplied key is used transiently — never stored."""
    body = request.get_json(silent=True) or {}

    api_key: str = body.get("apiKey", "").strip()
    analysis_type: str = body.get("type", "summary")
    language: str = body.get("language", "en")
    model: str = body.get("model", "claude-sonnet-4-6")
    force: bool = bool(body.get("force", False))

    if not api_key:
        return jsonify({"error": "apiKey is required"}), 400
    if analysis_type not in ("summary", "categories", "compare", "trends"):
        return jsonify({"error": "Invalid analysis type"}), 400

    snapshots = _latest_snapshots()
    if not snapshots:
        return jsonify({"error": "No trending data available. Run aggregation first."}), 404

    platforms_data = {s.platform: s.items[:20] for s in snapshots}
    hash_src = json.dumps(platforms_data, sort_keys=True, ensure_ascii=False)
    data_hash = hashlib.sha256(
        f"{analysis_type}:{language}:{hash_src}".encode()
    ).hexdigest()

    if not force:
        cached = AnalysisCache.query.filter_by(data_hash=data_hash).first()
        if cached:
            return jsonify({"cached": True, **cached.to_dict()})

    try:
        result = _call_claude(api_key, model, analysis_type, language, platforms_data)
    except Exception as exc:
        msg = str(exc)
        if "authentication" in msg.lower() or "api_key" in msg.lower() or "invalid" in msg.lower():
            return jsonify({"error": "Invalid API key"}), 401
        return jsonify({"error": f"AI error: {msg}"}), 500

    entry = AnalysisCache(
        analysis_type=analysis_type,
        language=language,
        model=model,
        data_hash=data_hash,
    )
    entry.result = result
    db.session.add(entry)
    db.session.commit()

    return jsonify({"cached": False, **entry.to_dict()})


@api_bp.route("/analysis/cached")
def get_cached_analysis():
    """Return the latest cached result for each analysis type."""
    language = request.args.get("language", "en")
    results = {}
    for atype in ("summary", "categories", "compare", "trends"):
        row = (
            AnalysisCache.query
            .filter_by(analysis_type=atype, language=language)
            .order_by(AnalysisCache.created_at.desc())
            .first()
        )
        if row:
            results[atype] = row.to_dict()
    return jsonify(results)


@api_bp.route("/search")
def search():
    """Full-text search across the latest trending items."""
    q = request.args.get("q", "").strip().lower()
    if not q:
        return jsonify([])

    matches = []
    for snapshot in _latest_snapshots():
        for item in snapshot.items:
            if q in item.get("title", "").lower():
                matches.append({"platform": snapshot.platform, "item": item})
    return jsonify(matches)
