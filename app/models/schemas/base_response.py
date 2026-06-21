from typing import Generic, TypeVar, Optional, Any, List, Dict, Union
from pydantic import BaseModel, Field
from pydantic.generics import GenericModel
from datetime import datetime, timezone

T = TypeVar("T")


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)

class PaginationMeta(BaseModel):
    total: int = Field(..., ge=0, description="Total number of items")
    page: int = Field(..., ge=1, description="Current page number")
    page_size: int = Field(..., ge=1, description="Number of items per page")
    total_pages: int = Field(..., ge=0, description="Total number of pages")


class PaginatedData(GenericModel, Generic[T]):
    items: List[T] = Field(..., description="List of items for this page")
    pagination: PaginationMeta = Field(..., description="Pagination metadata")


class ApiResponse(GenericModel, Generic[T]):

    success: bool = Field(default=True, description="Top-level outcome flag. true = 2xx, false = 4xx/5xx")
    status: int = Field(..., ge=100, le=599, description="HTTP status code mirrored in body")
    title: str = Field(..., description='Short human-readable summary, e.g. "User created"')
    details: Optional[Any] = Field(None, description="Optional longer explanation for developers")
    data: Optional[Union[T, PaginatedData[T]]] = Field(
        None,
        description="Response payload for successful responses. For lists use PaginatedData, never a bare array."
    )
    error_code: Optional[str] = Field(
        None,
        description="Machine-readable error code, SCREAMING_SNAKE_CASE, present on error responses only"
    )
    errors: Optional[Dict[str, List[str]]] = Field(
        None,
        description="Validation errors mapping (only for 422 Unprocessable Entity). Keys = field names, values = list of messages"
    )
    path: Optional[str] = Field(None, description="Request URI that produced this response")
    timestamp: datetime = Field(default_factory=_utc_now, description="UTC timestamp (ISO8601 with timezone)")


    class Config:
        extra = "forbid"
        validate_assignment = True
        json_encoders = {
            datetime: lambda v: v.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")
        }

    # Convenience constructors
    @classmethod
    def ok(
        cls,
        data: Optional[T] = None,
        *,
        title: str = "Success",
        status: int = 200,
        details: Optional[str] = None,
        path: Optional[str] = None,
    ) -> "ApiResponse[T]":
        return cls(
            status=status,
            title=title,
            details=details,
            data=data,
            path=path,
        )

    @classmethod
    def error(
        cls,
        *,
        status: int,
        title: str,
        error_code: Optional[str] = None,
        details: Optional[str] = None,
        errors: Optional[Dict[str, List[str]]] = None,
        path: Optional[str] = None,
    ) -> "ApiResponse[Any]":
        return cls(
            status=status,
            title=title,
            details=details,
            error_code=error_code,
            errors=errors,
            path=path,
            success=False,
        )
