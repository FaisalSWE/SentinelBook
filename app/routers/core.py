import hashlib
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.db_models import Resource, User
from app.models.schemas import (
    ResourceCreate,
    ResourceResponse,
    UserCreate,
    UserResponse,
)

router = APIRouter(tags=["Users & Resources"])


@router.post("/users", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(payload: UserCreate, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == payload.email).first()
    if existing:
        raise HTTPException(status_code=409, detail="Email already registered")

    # Simple hash for now (we can upgrade to bcrypt later)
    password_hash = hashlib.sha256(payload.password.encode()).hexdigest()
    user = User(full_name=payload.full_name, email=payload.email, password_hash=password_hash)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.post("/resources", response_model=ResourceResponse, status_code=status.HTTP_201_CREATED)
def create_resource(payload: ResourceCreate, db: Session = Depends(get_db)):
    resource = Resource(**payload.model_dump())
    db.add(resource)
    db.commit()
    db.refresh(resource)
    return resource


@router.get("/resources", response_model=list[ResourceResponse])
def list_resources(db: Session = Depends(get_db)):
    return db.query(Resource).filter(Resource.is_active == True).all()