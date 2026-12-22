from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.models import User, RefreshToken, UserPreference
from app.schemas.schemas import ApiResponse, UserCreate, UserLogin, TokenResponse, UserOut, RefreshTokenRequest, UserPreferenceSchema
from app.security import hash_password, verify_password, hash_token, create_access_token, create_refresh_token, get_current_user

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=ApiResponse[TokenResponse])
def register(user_in: UserCreate, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.email == user_in.email).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User with this email already exists"
        )
    
    user = User(
        email=user_in.email,
        password_hash=hash_password(user_in.password),
        full_name=user_in.full_name,
        role="USER"
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    # Initialize default user preferences
    pref = UserPreference(user_id=user.id)
    db.add(pref)
    db.commit()

    access_token = create_access_token({"sub": user.id})
    refresh_token = create_refresh_token({"sub": user.id})

    # Store hashed refresh token
    ref_obj = RefreshToken(
        user_id=user.id,
        token_hash=hash_token(refresh_token),
        expires_at=datetime.utcnow() + timedelta(days=7)
    )

    db.add(ref_obj)
    db.commit()

    user_out = UserOut.model_validate(user)
    if user.preferences:
        user_out.preferences = UserPreferenceSchema.model_validate(user.preferences)

    return ApiResponse(data=TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        user=user_out
    ))

@router.post("/login", response_model=ApiResponse[TokenResponse])
def login(user_in: UserLogin, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.email == user_in.email).first()
    if not user or not verify_password(user_in.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    access_token = create_access_token({"sub": user.id})
    refresh_token = create_refresh_token({"sub": user.id})

    ref_obj = RefreshToken(
        user_id=user.id,
        token_hash=hash_token(refresh_token),
        expires_at=datetime.utcnow() + timedelta(days=7)
    )

    db.add(ref_obj)
    db.commit()

    user_out = UserOut.model_validate(user)
    if user.preferences:
        user_out.preferences = UserPreferenceSchema.model_validate(user.preferences)

    return ApiResponse(data=TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        user=user_out
    ))

@router.get("/me", response_model=ApiResponse[UserOut])
def get_me(current_user: User = Depends(get_current_user)):
    user_out = UserOut.model_validate(current_user)
    if current_user.preferences:
        user_out.preferences = UserPreferenceSchema.model_validate(current_user.preferences)
    return ApiResponse(data=user_out)

@router.post("/refresh", response_model=ApiResponse[dict])
def refresh_token(req: RefreshTokenRequest, db: Session = Depends(get_db)):
    ref = db.query(RefreshToken).filter(RefreshToken.token_hash == hash_token(req.refresh_token)).first()
    if not ref or ref.revoked_at is not None:
        raise HTTPException(status_code=401, detail="Invalid refresh token")
    
    new_access = create_access_token({"sub": ref.user_id})
    return ApiResponse(data={"access_token": new_access, "token_type": "bearer"})
