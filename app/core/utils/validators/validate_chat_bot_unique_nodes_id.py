from typing import List
from app.core.exceptions.validation_exceptions import BaseValidationException
from app.core.utils.enums.validation_error_code_enum import ValidationErrorCode


def check_unique_ids(nodes: List, field: str = "nodes") -> List:
    ids: List[str] = [n.id for n in nodes]
    if len(ids) != len(set(ids)):
        raise BaseValidationException(
            message="Duplicate FlowNode.id detected",
            validation_error_code=ValidationErrorCode.DUPLICATE_NODE_ID,
            field=field
        )
    return nodes