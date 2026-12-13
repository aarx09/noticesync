from shared.authorization import (
    get_current_user,
    UnauthorizedError,
    ForbiddenError
)
from shared.response import success, error


def lambda_handler(event, context):

    try:
        user = get_current_user(event)

        return success({
            "userId": user["userId"],
            "name": user.get("name"),
            "role": user.get("role"),
            "department": user.get("department"),
            "semester": user.get("semester"),
            "section": user.get("section"),
            "groupIds": user.get("groupIds", [])
        })

    except UnauthorizedError as exc:
        return error(str(exc), 401)

    except ForbiddenError as exc:
        return error(str(exc), 403)

    except Exception:
        return error("Unable to retrieve user", 500)