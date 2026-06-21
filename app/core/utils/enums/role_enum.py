from enum import Enum

class RoleEnum(str, Enum):
    TENANT = "TENANT_ADMIN"
    CLIENT = "CLIENT"
    SUPER_ADMIN = "SUPER_ADMIN"