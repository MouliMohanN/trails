from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy.orm import Session

from . import crud, models, schemas
from .database import engine, get_db

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="App 1 — Items API (Redis read-through cache)")


@app.post("/items", response_model=schemas.ItemOut, status_code=201)
def create_item(payload: schemas.ItemCreate, db: Session = Depends(get_db)):
    """Create an item. Writes to Postgres and warms the Redis cache."""
    return crud.create_item(db, payload)


@app.get("/items/{item_id}", response_model=schemas.ItemResponse)
def get_item(item_id: int, db: Session = Depends(get_db)):
    """
    Fetch an item by ID.
    Returns `source: cache` when served from Redis, `source: db` on a cache miss
    (and populates the cache for subsequent requests).
    """
    result = crud.get_item(db, item_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Item not found")
    return result
