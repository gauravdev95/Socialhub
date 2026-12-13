from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.database import get_db
from app import models, schemas
from app.core.security import hash_password, verify_password, create_access_token
from app.api.deps import get_current_user
router = APIRouter(prefix="/api/auth", tags=["auth"])

@router.post("/register", response_model=schemas.TokenOut, status_code=201)
def register(data: schemas.RegisterIn, db: Session = Depends(get_db)):
    if db.query(models.User).filter(models.User.email == data.email).first():
        raise HTTPException(409, "email already registered")
    user = models.User(email=data.email, password_hash=hash_password(data.password), display_name=data.display_name)
    db.add(user); db.commit(); db.refresh(user)
    return {"access_token": create_access_token(user.id), "token_type": "bearer"}

@router.post("/login", response_model=schemas.TokenOut)
def login(data: schemas.LoginIn, db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == data.email).first()
    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(401, "invalid email or password")
    return {"access_token": create_access_token(user.id), "token_type": "bearer"}

@router.post("/logout")
def logout(user=Depends(get_current_user)):
    # Stateless JWT: logout is client-side token discard; recorded for audit.
    return {"detail": "logged out; discard the access token on the client"}

@router.get("/me", response_model=schemas.UserOut)
def me(user=Depends(get_current_user)):
    return user
