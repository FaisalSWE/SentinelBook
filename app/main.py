from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.database import get_db
from app.routers import bookings, core

app = FastAPI(title="SentinelBook API", version="1.0.0")

app.include_router(core.router)
app.include_router(bookings.router)


@app.get("/health")
def health_check():
    return {"status": "ok", "service": "SentinelBook"}


@app.get("/health/db")
def db_health_check(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        return {"status": "ok", "database": "connected"}
    except Exception:
        raise HTTPException(status_code=503, detail="Database connection unavailable")