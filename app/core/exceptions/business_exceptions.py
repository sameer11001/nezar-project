from typing import Any, Optional
from fastapi import status
from app.core.utils.enums.error_code_enum import ErrorCode
from app.core.exceptions.GlobalException import GlobalException

class TokenExpiredException(GlobalException):
    """Token has expired and needs to be refreshed"""
    
    default_status_code = status.HTTP_401_UNAUTHORIZED
    default_error_code = ErrorCode.TOKEN_EXPIRED

    def __init__(
        self,
        message: str = "Token has expired",
        details: Optional[Any] = None,
    ):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            error_code=ErrorCode.TOKEN_EXPIRED,
            message=message,
            details=details,
            headers={"WWW-Authenticate": "Bearer"},
        )


class TokenInvalidException(GlobalException):
    """Token is invalid or malformed"""
    
    default_status_code = status.HTTP_401_UNAUTHORIZED
    default_error_code = ErrorCode.TOKEN_INVALID

    def __init__(
        self,
        message: str = "Invalid token",
        details: Optional[Any] = None,
    ):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            error_code=ErrorCode.TOKEN_INVALID,
            message=message,
            details=details,
            headers={"WWW-Authenticate": "Bearer"},
        )


class TokenNotFoundException(GlobalException):
    """Token not found in the request"""
    
    default_status_code = status.HTTP_401_UNAUTHORIZED
    default_error_code = ErrorCode.TOKEN_NOT_FOUND

    def __init__(
        self,
        message: str = "Token not found",
        details: Optional[Any] = None,
    ):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            error_code=ErrorCode.TOKEN_NOT_FOUND,
            message=message,
            details=details,
            headers={"WWW-Authenticate": "Bearer"},
        )


class InvalidCredentialsException(GlobalException):
    """Invalid username or password"""
    
    default_status_code = status.HTTP_401_UNAUTHORIZED
    default_error_code = ErrorCode.INVALID_CREDENTIALS

    def __init__(
        self,
        message: str = "Invalid credentials",
        details: Optional[Any] = None,
    ):
        super().__init__(
            status_code=status.HTTP_401_UNAUTHORIZED,
            error_code=ErrorCode.INVALID_CREDENTIALS,
            message=message,
            details=details,
        )


class EmailAlreadyExistsException(GlobalException):
    """Email address is already registered"""
    
    default_status_code = status.HTTP_409_CONFLICT
    default_error_code = ErrorCode.EMAIL_ALREADY_EXISTS

    def __init__(
        self,
        message: str = "Email already exists",
        details: Optional[Any] = None,
    ):
        super().__init__(
            status_code=status.HTTP_409_CONFLICT,
            error_code=ErrorCode.EMAIL_ALREADY_EXISTS,
            message=message,
            details=details,
        )


class UserNotFoundException(GlobalException):
    """User not found in the system"""
    
    default_status_code = status.HTTP_404_NOT_FOUND
    default_error_code = ErrorCode.NOT_FOUND

    def __init__(
        self,
        message: str = "User not found",
        details: Optional[Any] = None,
    ):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            error_code=ErrorCode.NOT_FOUND,
            message=message,
            details=details,
        )

class QuotaExceededException(GlobalException):
    """Quota or rate limit has been exceeded"""
    
    default_status_code = status.HTTP_429_TOO_MANY_REQUESTS
    default_error_code = ErrorCode.QUOTA_EXCEEDED

    def __init__(
        self,
        message: str = "Quota exceeded",
        details: Optional[Any] = None,
    ):
        super().__init__(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            error_code=ErrorCode.QUOTA_EXCEEDED,
            message=message,
            details=details,
        )

class DataBaseException(GlobalException):
    """Database operation failed"""
    
    default_status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
    default_error_code = ErrorCode.DATABASE_ERROR

    def __init__(
        self,
        message: str = "Database error occurred",
        details: Optional[Any] = None,
    ):
        super().__init__(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            error_code=ErrorCode.DATABASE_ERROR,
            message=message,
            details=details,
        )


DatabaseException = DataBaseException


class DatabaseIntegrityException(GlobalException):
    """Database integrity constraint violation"""
    
    default_status_code = status.HTTP_409_CONFLICT
    default_error_code = ErrorCode.DATABASE_INTEGRITY_ERROR

    def __init__(
        self,
        message: str = "Database integrity error",
        details: Optional[Any] = None,
    ):
        super().__init__(
            status_code=status.HTTP_409_CONFLICT,
            error_code=ErrorCode.DATABASE_INTEGRITY_ERROR,
            message=message,
            details=details,
        )

class ExternalAPIException(GlobalException):
    """External API call failed"""
    
    default_status_code = status.HTTP_502_BAD_GATEWAY
    default_error_code = ErrorCode.EXTERNAL_API_ERROR

    def __init__(
        self,
        message: str = "External API error",
        details: Optional[Any] = None,
    ):
        super().__init__(
            status_code=status.HTTP_502_BAD_GATEWAY,
            error_code=ErrorCode.EXTERNAL_API_ERROR,
            message=message,
            details=details,
        )

class FileNotFoundException(GlobalException):
    """File not found"""
    
    default_status_code = status.HTTP_404_NOT_FOUND
    default_error_code = ErrorCode.FILE_NOT_FOUND

    def __init__(
        self,
        message: str = "File not found",
        details: Optional[Any] = None,
    ):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            error_code=ErrorCode.FILE_NOT_FOUND,
            message=message,
            details=details,
        )


class InvalidFileTypeException(GlobalException):
    """Invalid or unsupported file type"""
    
    default_status_code = status.HTTP_400_BAD_REQUEST
    default_error_code = ErrorCode.INVALID_FILE_TYPE

    def __init__(
        self,
        message: str = "Invalid file type",
        details: Optional[Any] = None,
    ):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code=ErrorCode.INVALID_FILE_TYPE,
            message=message,
            details=details,
        )


class MediaUploadException(GlobalException):
    
    default_status_code = status.HTTP_500_INTERNAL_SERVER_ERROR
    default_error_code = ErrorCode.MEDIA_UPLOAD_ERROR

    def __init__(
        self,
        message: str = "Media upload failed",
        details: Optional[Any] = None,
    ):
        super().__init__(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            error_code=ErrorCode.MEDIA_UPLOAD_ERROR,
            message=message,
            details=details,
        )


class PlanNotFoundException(GlobalException):
    
    default_status_code = status.HTTP_404_NOT_FOUND
    default_error_code = ErrorCode.PLAN_NOT_FOUND

    def __init__(
        self,
        message: str = "Plan not found",
        details: Optional[Any] = None,
    ):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            error_code=ErrorCode.PLAN_NOT_FOUND,
            message=message,
            details=details,
        )


class SubscriptionNotFoundException(GlobalException):
    
    default_status_code = status.HTTP_404_NOT_FOUND
    default_error_code = ErrorCode.SUBSCRIPTION_NOT_FOUND

    def __init__(
        self,
        message: str = "Subscription not found",
        details: Optional[Any] = None,
    ):
        super().__init__(
            status_code=status.HTTP_404_NOT_FOUND,
            error_code=ErrorCode.SUBSCRIPTION_NOT_FOUND,
            message=message,
            details=details,
        )


class PaymentFailedException(GlobalException):
    
    default_status_code = status.HTTP_402_PAYMENT_REQUIRED
    default_error_code = ErrorCode.PAYMENT_FAILED

    def __init__(
        self,
        message: str = "Payment failed",
        details: Optional[Any] = None,
    ):
        super().__init__(
            status_code=status.HTTP_402_PAYMENT_REQUIRED,
            error_code=ErrorCode.PAYMENT_FAILED,
            message=message,
            details=details,
        )


class InvalidSubscriptionStateException(GlobalException):
    
    default_status_code = status.HTTP_400_BAD_REQUEST
    default_error_code = ErrorCode.INVALID_SUBSCRIPTION_STATE

    def __init__(
        self,
        message: str = "Invalid subscription state",
        details: Optional[Any] = None,
    ):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code=ErrorCode.INVALID_SUBSCRIPTION_STATE,
            message=message,
            details=details,
        )


class DuplicatePaymentException(GlobalException):
    
    default_status_code = status.HTTP_409_CONFLICT
    default_error_code = ErrorCode.DUPLICATE_PAYMENT

    def __init__(
        self,
        message: str = "Duplicate payment detected",
        details: Optional[Any] = None,
    ):
        super().__init__(
            status_code=status.HTTP_409_CONFLICT,
            error_code=ErrorCode.DUPLICATE_PAYMENT,
            message=message,
            details=details,
        )

class MessagingException(GlobalException):
    
    default_status_code = status.HTTP_400_BAD_REQUEST
    default_error_code = ErrorCode.MESSAGING_ERROR
    
    def __init__(self, message: str, error_code: Optional[ErrorCode] = None, details: Optional[Any] = None):
        super().__init__(
            status_code=status.HTTP_400_BAD_REQUEST,
            error_code=error_code or ErrorCode.MESSAGING_ERROR,
            message=message,
            details=details,
        )


class ProviderError(MessagingException):
    default_status_code = status.HTTP_400_BAD_REQUEST
    
    def __init__(
        self, 
        message: str, 
        error_code: Optional[ErrorCode] = None,
        status_code: Optional[int] = None,
        is_temporary: bool = False
    ):
        super().__init__(message, error_code)
        self.status_code = status_code or self.default_status_code
        self.is_temporary = is_temporary


class ProviderTemporaryError(ProviderError):
    def __init__(self, message: str, error_code: Optional[ErrorCode] = None, status_code: Optional[int] = None):
        super().__init__(message, error_code, status_code, is_temporary=True)


class ProviderPermanentError(ProviderError):
    def __init__(self, message: str, error_code: Optional[ErrorCode] = None, status_code: Optional[int] = None):
        super().__init__(message, error_code, status_code, is_temporary=False)


class CircuitOpenError(MessagingException):
    def __init__(self, channel: str):
        super().__init__(
            f"Circuit breaker open for {channel}, service temporarily unavailable",
            error_code=ErrorCode.CIRCUIT_OPEN_ERROR
        )


class RateLimitExceededError(MessagingException):
    def __init__(self, message: str, retry_after: Optional[int] = None):
        super().__init__(message, error_code=ErrorCode.RATE_LIMIT_EXCEEDED_ERROR)
        self.retry_after = retry_after


class UnsupportedChannelError(MessagingException):
    def __init__(self, channel: str):
        super().__init__(
            f"Channel {channel} is not supported",
            error_code=ErrorCode.UNSUPPORTED_CHANNEL_ERROR
        )
        self.channel = channel
