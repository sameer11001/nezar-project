
from app.core.exceptions.validation_exceptions import NameValidationException
from app.core.utils.enums.validation_error_code_enum import ValidationErrorCode



def validate_names(value: str, field: str = "name") -> str:
    if not value.strip():
        raise NameValidationException(
            validation_error_code=ValidationErrorCode.NAME_EMPTY,
            message="Name cannot be empty",
            field=field
        )
    return value.strip()

