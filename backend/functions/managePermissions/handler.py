from shared.authorization import (
    get_current_user,
    ROLE_ACTIONS,
    UnauthorizedError,
    ForbiddenError
)
from shared.database import create_item, get_item
from shared.validation import (
    parse_body,
    validate_string,
    validate_groups,
    ValidationError
)
from shared.response import success, error


def lambda_handler(event, context):

    try:
        admin = get_current_user(event)

        if admin.get("isAdmin") is not True:
            return error("Administrator access required", 403)

        body = parse_body(event)

        user_id = validate_string(
            body.get("userId"), "userId"
        )

        target = get_item(
            "users", {"userId": user_id}
        )

        if not target:
            return error("User not found", 404)

        actions = body.get("allowedActions", [])

        if not isinstance(actions, list):
            return error("Invalid allowedActions", 400)

        if not all(
            isinstance(action, str)
            for action in actions
        ):
            return error("Invalid action", 400)

        permitted = ROLE_ACTIONS.get(
            target.get("role"), set()
        )

        if not set(actions).issubset(permitted):
            return error("Actions exceed role permissions", 400)

        groups = body.get("groupIds", [])

        if groups:
            groups = validate_groups(groups)
        elif groups != []:
            return error("Invalid groupIds", 400)

        for group_id in groups:

            if not get_item(
                "groups", {"groupId": group_id}
            ):
                return error("Unknown group", 400)

        record = {
            "userId": user_id,
            "allowedActions": actions,
            "groupIds": groups,
            "assignedBy": admin["userId"]
        }

        create_item("permissions", record)

        return success(record)

    except UnauthorizedError as exc:
        return error(str(exc), 401)

    except ForbiddenError as exc:
        return error(str(exc), 403)

    except ValidationError as exc:
        return error(str(exc), 400)

    except Exception:
        return error("Permission update failed", 500)