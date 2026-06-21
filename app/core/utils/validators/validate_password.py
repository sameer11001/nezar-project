import re

from app.core.exceptions.validation_exceptions import PasswordValidationException
from app.core.utils.enums.validation_error_code_enum import ValidationErrorCode


def validate_password(value: str, field: str = "password") -> str:
    if len(value) < 8:
        raise PasswordValidationException(
            validation_error_code=ValidationErrorCode.PASSWORD_TOO_SHORT,
            message="Password must be at least 8 characters long",
            field=field
        )
    if not re.search(r"[A-Z]", value):
        raise PasswordValidationException(
            validation_error_code=ValidationErrorCode.PASSWORD_MISSING_UPPERCASE,
            message="Password must contain at least one uppercase letter",
            field=field
        )
    if not re.search(r"[a-z]", value):
        raise PasswordValidationException(
            validation_error_code=ValidationErrorCode.PASSWORD_MISSING_LOWERCASE,
            message="Password must contain at least one lowercase letter",
            field=field
        )
    if not re.search(r"[0-9]", value):
        raise PasswordValidationException(
            validation_error_code=ValidationErrorCode.PASSWORD_MISSING_NUMBER,
            message="Password must contain at least one number",
            field=field
        )
    return value


def validate_password_login(value: str, field: str = "password") -> str:
    if len(value) < 8:
        raise PasswordValidationException(
            validation_error_code=ValidationErrorCode.PASSWORD_TOO_SHORT,
            message="Password must be at least 8 characters long",
            field=field
        )
    return value
