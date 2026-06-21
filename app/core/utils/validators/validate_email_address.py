import re

from app.core.exceptions.validation_exceptions import EmailValidationException
from app.core.utils.enums.validation_error_code_enum import ValidationErrorCode


def validate_email_address(value: str, field: str = "email") -> str:
    email_pattern = re.compile(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$")

    if not email_pattern.match(value):
        raise EmailValidationException(
            validation_error_code=ValidationErrorCode.INVALID_EMAIL_FORMAT,
            message="Invalid email address",
            field=field
        )
    return value
