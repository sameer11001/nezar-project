from typing import List, Type, Dict, Any
from app.core.exceptions.GlobalException import GlobalException

def generate_responses(
    exceptions: List[Type[GlobalException]],
    default_exception: bool = False
) -> Dict[int, Dict[str, Any]]:
    """
    Generate OpenAPI response schema for a list of exception classes.
    Args:
        exceptions: List of exception classes to generate responses for
        default_exception: Whether to include a default exception response
    Returns:
        Dictionary mapping HTTP status codes to response schemas
    """
    responses: Dict[int, Dict[str, Any]] = {}
            
    for exception_cls in exceptions:
        if not hasattr(exception_cls, "exception_response"):
            raise TypeError(
                f"{exception_cls.__name__} must implement exception_response() class method"
            )
        exception_response = exception_cls.exception_response()
        for status_code, response_schema in exception_response.items():
            if not isinstance(response_schema, dict):
                raise TypeError(
                    f"Response schema for status code {status_code} must be a dictionary"
                )
            if not isinstance(response_schema["content"], dict):
                raise TypeError(
                    f"Response schema for status code {status_code} must contain a 'content' dictionary"
                )
            if status_code in responses:
                existing_examples = responses[status_code]["content"]["application/json"]["examples"]
                new_example = response_schema["content"]["application/json"]["examples"]
                existing_examples.update(new_example)
            else:
                responses[status_code] = response_schema
    return responses