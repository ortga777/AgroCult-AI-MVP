from uuid import uuid4
import jwt
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from app.db import get_db
from app.models.organization import MembershipModel, OrganizationModel, UserModel
from app.schemas import AuthLogin, AuthRegister, AuthToken, CurrentUser
from app.services.auth import create_access_token, decode_access_token, hash_password, verify_password

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")
router = APIRouter(prefix="/auth", tags=["auth"])

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)) -> UserModel:
    try:
        user_id = decode_access_token(token)
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or expired token", headers={"WWW-Authenticate": "Bearer"})
    user = db.get(UserModel, user_id)
    if not user or not user.is_active:
        raise HTTPException(status_code=401, detail="User not found or inactive", headers={"WWW-Authenticate": "Bearer"})
    return user

@router.post("/register", response_model=AuthToken, status_code=201)
def register(payload: AuthRegister, db: Session = Depends(get_db)):
    email = payload.email.strip().lower()
    if db.query(UserModel).filter(UserModel.email == email).first():
        raise HTTPException(409, "Email already registered")
    slug = payload.organization_name.strip().lower().replace(" ", "-")
    if db.query(OrganizationModel).filter(OrganizationModel.slug == slug).first():
        slug = f"{slug}-{uuid4().hex[:6]}"
    org = OrganizationModel(id=f"ORG-{uuid4().hex[:8].upper()}", name=payload.organization_name.strip(), slug=slug)
    user = UserModel(id=f"USR-{uuid4().hex[:8].upper()}", email=email, full_name=payload.full_name.strip(), password_hash=hash_password(payload.password))
    membership = MembershipModel(id=f"MEM-{uuid4().hex[:8].upper()}", organization_id=org.id, user_id=user.id, role="owner")
    db.add_all([org, user])
    db.flush()
    db.add(membership)
    db.commit()
    return AuthToken(access_token=create_access_token(user.id), user=CurrentUser(id=user.id, email=user.email, full_name=user.full_name, organization_id=org.id, role="owner"))

@router.post("/login", response_model=AuthToken)
def login(payload: AuthLogin, db: Session = Depends(get_db)):
    user = db.query(UserModel).filter(UserModel.email == payload.email.strip().lower()).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(401, "Invalid email or password", headers={"WWW-Authenticate": "Bearer"})
    membership = db.query(MembershipModel).filter(MembershipModel.user_id == user.id).first()
    if not membership:
        raise HTTPException(403, "User has no organization membership")
    return AuthToken(access_token=create_access_token(user.id), user=CurrentUser(id=user.id, email=user.email, full_name=user.full_name, organization_id=membership.organization_id, role=membership.role))

@router.get("/me", response_model=CurrentUser)
def me(user: UserModel = Depends(get_current_user), db: Session = Depends(get_db)):
    membership = db.query(MembershipModel).filter(MembershipModel.user_id == user.id).first()
    if not membership:
        raise HTTPException(403, "User has no organization membership")
    return CurrentUser(id=user.id, email=user.email, full_name=user.full_name, organization_id=membership.organization_id, role=membership.role)
