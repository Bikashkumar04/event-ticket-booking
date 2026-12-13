from fastapi import APIRouter, HTTPException, Request

from app.core.security import issue_token
from app.routes.dependencies import CurrentUser, Database, unauthorized
from app.schemas.auth import Credentials, Registration, Token, UserView
from app.services.auth import DuplicateEmail, authenticate, create_user

router = APIRouter(prefix="/api/auth", tags=["authentication"])


@router.post("/register", response_model=UserView, status_code=201)
def register(payload: Registration, db: Database):
    try:
        return create_user(db, payload)
    except DuplicateEmail:
        raise HTTPException(409, "An account already uses this email") from None


@router.post("/login", response_model=Token)
def login(payload: Credentials, db: Database, request: Request):
    user = authenticate(db, payload)
    if user is None:
        raise unauthorized("Incorrect email or password")
    return Token(access_token=issue_token(user.id, request.app.state.settings))


@router.get("/me", response_model=UserView)
def me(user: CurrentUser):
    return user
