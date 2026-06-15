from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel


class RecordCreate(BaseModel):
    title: str
    content: Optional[str] = None


class RecordOut(BaseModel):
    id: int
    title: str
    content: Optional[str]
    created_at: datetime

    model_config = {"from_attributes": True}


class RecentEntry(BaseModel):
    id: int
    title: str
    created_at: str


class RedisMeta(BaseModel):
    total_count: int
    recent_records: List[RecentEntry]


class RecordResponse(BaseModel):
    record: RecordOut
    redis_meta: RedisMeta
