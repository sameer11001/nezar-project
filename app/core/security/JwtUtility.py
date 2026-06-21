from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List
import jwt
from fastapi import Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from app.core.config.settings import settings
from app.core.exceptions.business_exceptions import TokenExpiredException, TokenInvalidException
from app.core.exceptions.http_exceptions import UnauthorizedException
from app.core.utils.date_time_helper import DateTimeHelper

security = HTTPBearer()

def create_access_token(
    user_id: str,
    email: str,
    roles: List[str],
    business_profile_id: Optional[str] = None,
    expires_delta: Optional[timedelta] = None
) -> str:

    if expires_delta:
        expire = DateTimeHelper.now_utc() + expires_delta
    else:
        expire = DateTimeHelper.now_utc() + timedelta(minutes=settings.jwt_access_token_expire_minutes)
    
    payload = {
        "sub": str(user_id),
        "email": email,
        "role": roles,
        "exp": expire,
        "iat": DateTimeHelper.now_utc(),
        "type": "access"
    }
    
    if business_profile_id:
        payload["business_profile_id"] = str(business_profile_id)
    
    encoded_jwt = jwt.encode(
        payload,
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm
    )
    
    return encoded_jwt


def get_refresh_token_expiration(expires_delta: Optional[timedelta] = None) -> datetime:

    if expires_delta:
        return DateTimeHelper.now_utc() + expires_delta
    else:
        return DateTimeHelper.now_utc() + timedelta(days=settings.refresh_token_expire_days)


def decode_token(token: str, token_type: str = "access") -> Dict[str, Any]:

    try:
        secret_key = (
            settings.jwt_secret_key if token_type == "access"
            else settings.jwt_refresh_secret_key
        )
        
        payload = jwt.decode(
            token,
            secret_key,
            algorithms=[settings.jwt_algorithm]
        )
        
        if payload.get("type") != token_type:
            raise TokenInvalidException(
                message=f"Invalid token type. Expected {token_type}",
                details={"expected": token_type, "received": payload.get("type")}
            )
        
        return payload
        
    except jwt.ExpiredSignatureError:
        raise TokenExpiredException(
            message="Token has expired",
            details={"token_type": token_type}
        )
    except jwt.InvalidTokenError as e:
        raise TokenInvalidException(
            message="Invalid token",
            details={"error": str(e)}
        )


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
) -> Dict[str, Any]:

    if not credentials:
        raise UnauthorizedException(
            message="Authentication credentials not provided"
        )
    
    token = credentials.credentials
    
    try:
        payload = decode_token(token, token_type="access")
        
        user_data = {
            "user_id": payload.get("sub"),
            "email": payload.get("email"),
            "role": payload.get("role", []),
            "business_profile_id": payload.get("business_profile_id"),
        }
        
        if not user_data["user_id"]:
            raise TokenInvalidException(
                message="Invalid token payload",
                details={"reason": "Missing user_id"}
            )
        
        return user_data
        
    except (TokenExpiredException, TokenInvalidException):
        raise
    except Exception as e:
        raise UnauthorizedException(
            message="Could not validate credentials",
            details={"error": str(e)}
        )


async def get_current_active_user(
    current_user: Dict[str, Any] = Depends(get_current_user)
) -> Dict[str, Any]:

    return current_user


async def get_optional_user(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(HTTPBearer(auto_error=False))
) -> Optional[Dict[str, Any]]:

    if not credentials:
        return None
    
    try:
        token = credentials.credentials
        payload = decode_token(token, token_type="access")
        
        return {
            "user_id": payload.get("sub"),
            "email": payload.get("email"),
            "role": payload.get("role", []),
            "business_profile_id": payload.get("business_profile_id"),
        }
    except (TokenExpiredException, TokenInvalidException):
        return None
