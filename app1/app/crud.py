import json
import os
from typing import Optional

import redis
from sqlalchemy.orm import Session

from . import models, schemas

CACHE_TTL = 300  # seconds

_redis = redis.Redis(
    host=os.getenv("REDIS_HOST", "redis"),
    port=int(os.getenv("REDIS_PORT", 6379)),
    decode_responses=True,
)


def _cache_key(item_id: int) -> str:
    return f"item:{item_id}"


def _serialize(item: models.Item) -> dict:
    return {
        "id": item.id,
        "name": item.name,
        "description": item.description,
        "created_at": item.created_at.isoformat(),
    }


def create_item(db: Session, payload: schemas.ItemCreate) -> models.Item:
    item = models.Item(**payload.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    # warm the cache immediately after write
    _redis.setex(_cache_key(item.id), CACHE_TTL, json.dumps(_serialize(item)))
    return item


def get_item(db: Session, item_id: int) -> Optional[dict]:
    cached = _redis.get(_cache_key(item_id))
    if cached:
        return {"source": "cache", "data": json.loads(cached)}

    item = db.query(models.Item).filter(models.Item.id == item_id).first()
    if item is None:
        return None

    data = _serialize(item)
    _redis.setex(_cache_key(item_id), CACHE_TTL, json.dumps(data))
    return {"source": "db", "data": data}
