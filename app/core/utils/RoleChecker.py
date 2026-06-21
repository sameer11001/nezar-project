from typing import List
from fastapi import Depends
from app.core.security.JwtUtility import get_current_user
from app.core.utils.enums.role_enum import RoleEnum
from app.core.exceptions.http_exceptions import ForbiddenException


class RoleChecker:

    """
    Role checker class to check if the current user has the required roles.
    """
    def __init__(self, required_roles: List[RoleEnum]):

        self.required_roles = required_roles
    
    def __call__(self, current_user: dict = Depends(get_current_user)) -> dict:

        user_roles = current_user.get("role", [])
        
        user_role_enums: List[RoleEnum] = []
        for role in user_roles:
            try:
                user_role_enums.append(RoleEnum(role))
            except ValueError:
                continue
        
        has_required_role = any(role in user_role_enums for role in self.required_roles)
        
        if not has_required_role:
            raise ForbiddenException(
                message=f"Access denied. Required roles: {[role.value for role in self.required_roles]}",
                details={
                    "required_roles": [role.value for role in self.required_roles],
                    "user_roles": user_roles
                }
            )
        
        return current_user


def require_super_admin(current_user: dict = Depends(get_current_user)) -> dict:

    checker = RoleChecker(required_roles=[RoleEnum.SUPER_ADMIN])
    return checker(current_user)


def require_admin_or_super_admin(current_user: dict = Depends(get_current_user)) -> dict:

    checker = RoleChecker(required_roles=[RoleEnum.ADMINISTRATOR, RoleEnum.SUPER_ADMIN])
    return checker(current_user)
