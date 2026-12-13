from shared.database import get_item


class UnauthorizedError(Exception):
    pass


class ForbiddenError(Exception):
    pass


# Role-based restrictions
ROLE_ACTIONS = {
    "Student": {
        "view",
        "acknowledge"
    },

    "Faculty": {
        "view",
        "acknowledge",
        "submit",
        "approve",
        "reject",
        "revise",
        "trackAcknowledgements",
        "manageStaffSchedules"
    },

    "Rep": {
        "view",
        "acknowledge",
        "submit",
        "revise",
        "trackAcknowledgements"
    }
}


# Extract authenticated user ID
def get_user_id(event):

    claims = (
        event.get("requestContext", {})
        .get("authorizer", {})
        .get("jwt", {})
        .get("claims", {})
    )

    user_id = claims.get("sub")

    if not user_id:
        raise UnauthorizedError(
            "Authentication required"
        )

    return user_id


# Retrieve authenticated user
def get_current_user(event):

    user_id = get_user_id(event)

    user = get_item(
        "users",
        {"userId": user_id}
    )

    if not user:
        raise ForbiddenError(
            "User profile not found"
        )

    if user.get("role") not in ROLE_ACTIONS:
        raise ForbiddenError(
            "Invalid user role"
        )

    return user


# Retrieve assigned permissions
def get_permissions(user_id):

    return get_item(
        "permissions",
        {"userId": user_id}
    ) or {}


# Check role and assigned permissions
def has_permission(user, permissions, action):

    role = user.get("role")

    role_actions = ROLE_ACTIONS.get(
        role, set()
    )

    if action not in role_actions:
        return False

    if action in {"view", "acknowledge"}:
        return True

    return action in permissions.get(
        "allowedActions", []
    )


# Enforce action-level authorization
def require_permission(event, action):

    user = get_current_user(event)

    permissions = get_permissions(
        user["userId"]
    )

    if not has_permission(
        user, permissions, action
    ):
        raise ForbiddenError(
            f"Permission denied: {action}"
        )

    return user, permissions


# Check authorized audience groups
def require_group_access(permissions, group_ids):

    allowed_groups = set(
        permissions.get("groupIds", [])
    )

    requested_groups = set(group_ids)

    if (
        not requested_groups
        or not requested_groups.issubset(allowed_groups)
    ):
        raise ForbiddenError(
            "Unauthorized audience groups"
        )


# Check notice visibility
def can_view_notice(user_groups, notice):

    if notice.get("status") != "approved":
        return False

    audience_groups = set(
        notice.get("audienceGroups", [])
    )

    return bool(
        set(user_groups) & audience_groups
    )