from typing import List
import phonenumbers

from app.core.exceptions.validation_exceptions import PhoneValidationException
from app.core.utils.enums.validation_error_code_enum import ValidationErrorCode


def validate_phone_number(value: str, field: str = "phone_number") -> str:
    try:
        phone_number = phonenumbers.parse(value, None)
        if not phonenumbers.is_valid_number(phone_number):
            raise PhoneValidationException(
                validation_error_code=ValidationErrorCode.INVALID_PHONE_NUMBER_FORMAT,
                message="Invalid phone number format",
                field=field
            )
    except phonenumbers.NumberParseException:
        raise PhoneValidationException(
            validation_error_code=ValidationErrorCode.INVALID_PHONE_NUMBER_FORMAT,
            message="Invalid phone number format",
            field=field
        )
    return value

def validate_phone_list(numbers: List[str]) -> List[str]:
    for num in numbers:
        validate_phone_number(num)  
    return numbers


def validate_country_code(value: str, field: str = "country_code") -> str:

    if not value.startswith("+"):
        raise PhoneValidationException(
            validation_error_code=ValidationErrorCode.COUNTRY_CODE_MISSING_PLUS,
            message="Country code must start with '+'. Example: +962, +1",
            field=field
        )
    if not value[1:].isdigit():
        raise PhoneValidationException(
            validation_error_code=ValidationErrorCode.COUNTRY_CODE_INVALID_DIGITS,
            message="Country code must contain only digits after '+'",
            field=field
        )
    return value

def normalize_country_code(value: str, field: str = "country_code") -> str:
    if value.startswith("00"):
        value = "+" + value[2:]
    if not value.startswith("+"):
        raise PhoneValidationException(
            validation_error_code=ValidationErrorCode.COUNTRY_CODE_MISSING_PLUS,
            message="Country code must start with '+' or '00'. Example: +962 or 00962",
            field=field
        )
    if not value[1:].isdigit():
        raise PhoneValidationException(
            validation_error_code=ValidationErrorCode.COUNTRY_CODE_INVALID_DIGITS,
            message="Country code must contain only digits after '+'",
            field=field
        )
    return value