from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy.orm import Session

from . import crud, models, schemas
from .database import engine, get_db

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="App 2 — Records API (Redis activity counters)")


@app.post("/records", response_model=schemas.RecordOut, status_code=201)
def create_record(payload: schemas.RecordCreate, db: Session = Depends(get_db)):
    """
    Create a record. Writes to Postgres, increments a Redis total-count
    key, and prepends the record to a Redis recent-activity list (capped at 10).
    """
    return crud.create_record(db, payload)


@app.get("/records/{record_id}", response_model=schemas.RecordResponse)
def get_record(record_id: int, db: Session = Depends(get_db)):
    """
    Fetch a record by ID from Postgres and attach live Redis meta:
    total record count and the 10 most-recently created records.
    """
    result = crud.get_record(db, record_id)
    if result is None:
        raise HTTPException(status_code=404, detail="Record not found")
    return result
