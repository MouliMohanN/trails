import json
import os
from typing import Optional

import redis
from sqlalchemy.orm import Session

from . import models, schemas

RECENT_KEY = "records:recent"
COUNT_KEY = "records:total_count"
RECENT_MAX = 10

_redis = redis.Redis(
    host=os.getenv("REDIS_HOST", "redis"),
    port=int(os.getenv("REDIS_PORT", 6379)),
    decode_responses=True,
)


def _sync_count(db: Session) -> None:
    """Seed Redis counter from DB on first use."""
    if _redis.exists(COUNT_KEY):
        return
    count = db.query(models.Record).count()
    _redis.set(COUNT_KEY, count)


def create_record(db: Session, payload: schemas.RecordCreate) -> models.Record:
    record = models.Record(**payload.model_dump())
    db.add(record)
    db.commit()
    db.refresh(record)

    _redis.incr(COUNT_KEY)
    _redis.lpush(
        RECENT_KEY,
        json.dumps({"id": record.id, "title": record.title, "created_at": record.created_at.isoformat()}),
    )
    # keep the list bounded
    _redis.ltrim(RECENT_KEY, 0, RECENT_MAX - 1)

    return record


def get_record(db: Session, record_id: int) -> Optional[dict]:
    record = db.query(models.Record).filter(models.Record.id == record_id).first()
    if record is None:
        return None

    _sync_count(db)
    total = int(_redis.get(COUNT_KEY) or 0)
    recent_raw = _redis.lrange(RECENT_KEY, 0, -1)
    recent = [json.loads(r) for r in recent_raw]

    return {
        "record": {
            "id": record.id,
            "title": record.title,
            "content": record.content,
            "created_at": record.created_at.isoformat(),
        },
        "redis_meta": {
            "total_count": total,
            "recent_records": recent,
        },
    }
