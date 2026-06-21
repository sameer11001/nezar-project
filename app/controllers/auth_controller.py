from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel
from app.core.security.admin_auth import verify_password, create_access_token
from app.core.config.settings import settings

router = APIRouter(prefix="/api/auth", tags=["Auth"])

class LoginRequest(BaseModel):
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int  # seconds

@router.post("/login", response_model=TokenResponse)
def login(body: LoginRequest):
    if not verify_password(body.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")
    token = create_access_token()
    return TokenResponse(
        access_token=token, 
        token_type="bearer", 
        expires_in=settings.JWT_EXPIRE_MINUTES * 60
    )
