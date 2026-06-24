import json
from datetime import datetime, timezone
from db import db


class TrendingSnapshot(db.Model):
    __tablename__ = "trending_snapshots"

    id = db.Column(db.Integer, primary_key=True)
    platform = db.Column(db.String(50), nullable=False, index=True)
    fetched_at = db.Column(
        db.DateTime, nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )
    items_json = db.Column(db.Text, nullable=False)

    @property
    def items(self) -> list:
        return json.loads(self.items_json)

    @items.setter
    def items(self, value: list) -> None:
        self.items_json = json.dumps(value, ensure_ascii=False)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "platform": self.platform,
            "fetched_at": self.fetched_at.isoformat(),
            "items": self.items,
        }


class AnalysisCache(db.Model):
    __tablename__ = "analysis_cache"

    id = db.Column(db.Integer, primary_key=True)
    analysis_type = db.Column(db.String(50), nullable=False)
    language = db.Column(db.String(10), nullable=False, default="en")
    model = db.Column(db.String(100), nullable=False)
    data_hash = db.Column(db.String(64), nullable=False, index=True)
    result_json = db.Column(db.Text, nullable=False)
    created_at = db.Column(
        db.DateTime, nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

    @property
    def result(self) -> dict:
        return json.loads(self.result_json)

    @result.setter
    def result(self, value: dict) -> None:
        self.result_json = json.dumps(value, ensure_ascii=False)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "analysis_type": self.analysis_type,
            "language": self.language,
            "model": self.model,
            "created_at": self.created_at.isoformat(),
            "result": self.result,
        }
