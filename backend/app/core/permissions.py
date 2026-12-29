"""Explicit role -> permission matrix enforced on the backend."""

ROLE_PERMISSIONS: dict[str, set[str]] = {
    "CUSTOMER": {
        "basket:manage",
        "order:create",
        "order:read_own",
        "order:cancel_own",
        "review:create_own",
        "support:create_own",
        "support:read_own",
        "profile:manage_own",
        "favorites:manage_own",
        "notification:read_own",
    },
    "RESTAURANT_OWNER": {
        "restaurant:read_own",
        "restaurant:manage_own",
        "restaurant:apply",
        "menu:manage_own",
        "order:read_own_restaurant",
        "order:operate_own_restaurant",
        "analytics:read_own_restaurant",
        "support:create_own",
        "notification:read_own",
        "profile:manage_own",
    },
    "RESTAURANT_STAFF": {
        "restaurant:read_own",
        "menu:manage_own",
        "order:read_own_restaurant",
        "order:operate_own_restaurant",
        "notification:read_own",
        "profile:manage_own",
    },
    "COURIER": {
        "courier:read_own",
        "courier:manage_own",
        "delivery:read_offers",
        "delivery:operate_own",
        "notification:read_own",
        "profile:manage_own",
        "support:create_own",
    },
    "SUPER_ADMIN": {"*"},
    "OPERATIONS_ADMIN": {
        "admin:overview",
        "restaurant:manage_all",
        "restaurant:read_all",
        "courier:manage_all",
        "courier:read_all",
        "order:read_all",
        "order:operate_all",
        "dispatch:manage",
        "pricing:manage",
        "zones:manage",
        "catalog:manage",
        "settings:manage",
        "analytics:read_all",
        "notification:read_own",
        "profile:manage_own",
    },
    "SUPPORT_AGENT": {
        "admin:overview",
        "order:read_all",
        "order:intervene",
        "support:manage_all",
        "customer:read_all",
        "restaurant:read_all",
        "courier:read_all",
        "notification:read_own",
        "profile:manage_own",
    },
    "CATALOG_MANAGER": {
        "admin:overview",
        "catalog:manage",
        "restaurant:read_all",
        "restaurant:moderate_content",
        "notification:read_own",
        "profile:manage_own",
    },
    "ANALYST": {
        "admin:overview",
        "analytics:read_all",
        "order:read_all",
        "restaurant:read_all",
        "courier:read_all",
        "customer:read_all",
        "notification:read_own",
        "profile:manage_own",
    },
}

ALL_ROLES = set(ROLE_PERMISSIONS)


def has_permission(roles: set[str], permission: str) -> bool:
    for role in roles:
        grants = ROLE_PERMISSIONS.get(role, set())
        if "*" in grants or permission in grants:
            return True
    return False
