
import traceback
import json
from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import ValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.core.exceptions.GlobalException import GlobalException
from app.core.utils.enums.error_code_enum import ErrorCode
from app.models.schemas.base_response import ApiResponse


def _response_content(response: ApiResponse) -> dict:
    if hasattr(response, "model_dump"):
        return response.model_dump(mode="json")
    return json.loads(response.json())


async def global_exception_handler(
    request: Request, 
    exc: Exception
) -> JSONResponse:
    assert isinstance(exc, GlobalException)
    error_response = ApiResponse.error(
        status=exc.status_code,
        title=exc.message,
        error_code=exc.error_code.value,
        details=exc.details,
        path=request.url.path,
    )
    
    return JSONResponse(
        status_code=exc.status_code,
        content=_response_content(error_response),
        headers=exc.headers,
    )


async def validation_exception_handler(
    request: Request,
    exc: Exception
) -> JSONResponse:
    assert isinstance(exc, (RequestValidationError, ValidationError))
    validation_errors = {}
    for error in exc.errors():
        field_path = " -> ".join(str(loc) for loc in error.get("loc", []))
        validation_errors.setdefault(field_path, []).append(
            error.get("msg", "Validation error")
        )
    
    error_response = ApiResponse.error(
        status=status.HTTP_422_UNPROCESSABLE_ENTITY,
        title="Validation error occurred",
        error_code=ErrorCode.VALIDATION_ERROR.value,
        errors=validation_errors,
        path=request.url.path,
    )
    
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=_response_content(error_response),
    )


async def http_exception_handler(
    request: Request,
    exc: Exception
) -> JSONResponse:
    assert isinstance(exc, StarletteHTTPException)
    status_to_error_code = {
        400: ErrorCode.BAD_REQUEST,
        401: ErrorCode.UNAUTHORIZED,
        403: ErrorCode.FORBIDDEN,
        404: ErrorCode.NOT_FOUND,
        409: ErrorCode.CONFLICT_ERROR,
        422: ErrorCode.VALIDATION_ERROR,
        500: ErrorCode.INTERNAL_ERROR,
    }
    
    error_code = status_to_error_code.get(
        exc.status_code,
        ErrorCode.INTERNAL_ERROR
    )
    
    title = str(exc.detail)
    details = None
    detail_error_code = error_code.value

    if isinstance(exc.detail, dict):
        title = str(exc.detail.get("message", title))
        details = exc.detail.get("details")
        detail_error_code = str(exc.detail.get("error_code", detail_error_code))

    error_response = ApiResponse.error(
        status=exc.status_code,
        title=title,
        error_code=detail_error_code,
        details=details,
        path=request.url.path,
    )
    
    return JSONResponse(
        status_code=exc.status_code,
        content=_response_content(error_response),
        headers=getattr(exc, "headers", None),
    )


async def generic_exception_handler(
    request: Request,
    exc: Exception
) -> JSONResponse:

    error_traceback = "".join(traceback.format_exception(type(exc), exc, exc.__traceback__))
    print(f"Unhandled exception on {request.method} {request.url.path}:")
    print(error_traceback)
    
    # In production, you might want to use a proper logging system
    # logger.error(f"Unhandled exception: {error_traceback}")
    
    error_response = ApiResponse.error(
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        title="An unexpected error occurred",
        error_code=ErrorCode.INTERNAL_ERROR.value,
        details=None,  # Don't expose internal error details in production
        path=request.url.path,
    )
    
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=_response_content(error_response),
    )


def register_exception_handlers(app: FastAPI) -> None:

    app.add_exception_handler(GlobalException, global_exception_handler)
    
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    app.add_exception_handler(ValidationError, validation_exception_handler)
    
    # Standard HTTP exception handler
    app.add_exception_handler(StarletteHTTPException, http_exception_handler)
    
    # Generic catch-all handler (lowest priority)
    app.add_exception_handler(Exception, generic_exception_handler)
