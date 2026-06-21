from typing import Any, Optional
from fastapi import status
from app.core.utils.enums.error_code_enum import ErrorCode
from app.core.exceptions.GlobalException import GlobalException


class BadRequestException(GlobalException):
    """Bad request - The request is invalid or malformed"""
    
    default_status_code = status.HTTP_400_BAD_REQUEST
    default_error_code = ErrorCode.BAD_REQUEST

    def __init__(
        self,
        message: str = "Bad request",
        details: Optional[Any] = None,
        error_code: ErrorCode = ErrorCode.BAD_REQUEST,
    ):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code=error_code,
            message=message,
            details=details,
        )


class UnauthorizedException(GlobalException):
    """Unauthorized - Authentication is required"""
    
    default_status_code = status.HTTP_401_UNAUTHORIZED
    default_error_code = ErrorCode.UNAUTHORIZED

    def __init__(
        self,
        message: str = "Authentication required",
        details: Optional[Any] = None,
        error_code: ErrorCode = ErrorCode.UNAUTHORIZED,
    ):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            error_code=error_code,
            message=message,
            details=details,
            headers={"WWW-Authenticate": "Bearer"},
        )


class ForbiddenException(GlobalException):
    """Forbidden - Insufficient permissions to access the resource"""
    
    default_status_code = status.HTTP_403_FORBIDDEN
    default_error_code = ErrorCode.FORBIDDEN

    def __init__(
        self,
        message: str = "Access denied",
        details: Optional[Any] = None,
        error_code: ErrorCode = ErrorCode.FORBIDDEN,
    ):
        super().__init__(
            status_code=status.HTTP_403_FORBIDDEN,
            error_code=error_code,
            message=message,
            details=details,
        )


class NotFoundException(GlobalException):
    """Not found - The requested resource does not exist"""
    
    default_status_code = status.HTTP_404_NOT_FOUND
    default_error_code = ErrorCode.NOT_FOUND

    def __init__(
        self,
        message: str = "Resource not found",
        details: Optional[Any] = None,
        error_code: ErrorCode = ErrorCode.NOT_FOUND,
    ):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            error_code=error_code,
            message=message,
            details=details,
        )


class ConflictException(GlobalException):
    """Conflict - The request conflicts with the current state"""
    
    default_status_code = status.HTTP_409_CONFLICT
    default_error_code = ErrorCode.CONFLICT_ERROR

    def __init__(
        self,
        message: str = "Resource conflict",
        details: Optional[Any] = None,
        error_code: ErrorCode = ErrorCode.CONFLICT_ERROR,
    ):
        super().__init__(
            status_code=status.HTTP_409_CONFLICT,
            error_code=error_code,
            message=message,
            details=details,
        )


class UnprocessableEntityException(GlobalException):
    """Unprocessable entity - Validation error"""
    
    default_status_code = status.HTTP_422_UNPROCESSABLE_ENTITY
    default_error_code = ErrorCode.VALIDATION_ERROR

    def __init__(
        self,
        message: str = "Validation error",
        details: Optional[Any] = None,
        error_code: ErrorCode = ErrorCode.VALIDATION_ERROR,
    ):
        super().__init__(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            error_code=error_code,
            message=message,
            details=details,
        )


class InternalServerException(GlobalException):
    """Internal server error - An unexpected error occurred"""
    
    default_status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
    default_error_code = ErrorCode.INTERNAL_ERROR

    def __init__(
        self,
        message: str = "Internal server error",
        details: Optional[Any] = None,
        error_code: ErrorCode = ErrorCode.INTERNAL_ERROR,
    ):
        super().__init__(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            error_code=error_code,
            message=message,
            details=details,
        )
