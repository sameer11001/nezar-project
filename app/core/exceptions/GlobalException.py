from typing import Any, Dict, Optional
from fastapi import HTTPException, status
from app.core.utils.enums.error_code_enum import ErrorCode


class GlobalException(HTTPException):
    """
    Base exception class for all custom application exceptions.
    Extends FastAPI's HTTPException to provide consistent error responses.
    """

    def __init__(
        self,
        status_code: int,
        error_code: ErrorCode,
        message: str,
        details: Optional[Any] = None,
        headers: Optional[Dict[str, str]] = None,
    ):
        """
        Initialize a GlobalException.

        Args:
            status_code: HTTP status code for the response
            error_code: Application-specific error code from ErrorCode enum
            message: Human-readable error message
            details: Optional additional details about the error
            headers: Optional HTTP headers to include in the response
        """
        self.error_code = error_code
        self.message = message
        self.details = details
        
        # Call parent HTTPException with status_code and detail
        super().__init__(
            status_code=status_code,
            detail=message,
            headers=headers
        )

    @classmethod
    def exception_response(cls) -> Dict[int, Dict[str, Any]]:
        """
        Generate OpenAPI response schema for this exception.
        This method is used by generate_responses() to document API errors.

        Returns:
            Dictionary mapping status codes to response schemas
        """
        # Get the default status code and error code for this exception class
        # Subclasses should override this to provide specific examples
        status_code = getattr(cls, 'default_status_code', status.HTTP_500_INTERNAL_SERVER_ERROR)
        error_code = getattr(cls, 'default_error_code', ErrorCode.INTERNAL_ERROR)
        
        return {
            status_code: {
                "description": cls.__doc__ or "An error occurred",
                "content": {
                    "application/json": {
                        "examples": {
                            error_code.value: {
                                "summary": cls.__name__,
                                "value": {
                                    "success": False,
                                    "error_code": error_code.value,
                                    "message": cls.__doc__ or "An error occurred",
                                    "details": None,
                                    "timestamp": "2026-01-02T20:46:25.000Z",
                                    "path": "/api/v1/example"
                                }
                            }
                        }
                    }
                }
            }
        }

    def to_dict(self) -> Dict[str, Any]:
        """
        Convert exception to dictionary format for JSON response.

        Returns:
            Dictionary representation of the exception
        """
        return {
            "success": False,
            "error_code": self.error_code.value,
            "message": self.message,
            "details": self.details,
        }

    def __str__(self) -> str:
        """String representation of the exception"""
        return f"{self.__class__.__name__}: [{self.error_code.value}] {self.message}"

    def __repr__(self) -> str:
        """Detailed string representation for debugging"""
        return (
            f"{self.__class__.__name__}("
            f"status_code={self.status_code}, "
            f"error_code={self.error_code.value}, "
            f"message='{self.message}', "
            f"details={self.details})"
        )
