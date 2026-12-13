from uuid import uuid4

from shared.authorization import (
    require_permission,
    UnauthorizedError,
    ForbiddenError
)
from shared.database import create_item
from shared.validation import (
    parse_body,
    validate_string,
    validate_datetime,
    ValidationError
)
from shared.response import success, error


def lambda_handler(event, context):

    try:
        user, permissions = require_permission(
            event, "manageStaffSchedules"
        )

        body = parse_body(event)

        start = validate_datetime(
            body.get("startTime")
        )

        end = validate_datetime(
            body.get("endTime")
        )

        if end <= start:
            return error("Invalid schedule duration", 400)

        schedule = {
            "scheduleId": str(uuid4()),
            "userId": user["userId"],

            "title": validate_string(
                body.get("title"), "title", 200
            ),

            "startTime": start.isoformat(),
            "endTime": end.isoformat()
        }

        create_item(
            "staff_schedules", schedule
        )

        return success(schedule, 201)

    except UnauthorizedError as exc:
        return error(str(exc), 401)

    except ForbiddenError as exc:
        return error(str(exc), 403)

    except ValidationError as exc:
        return error(str(exc), 400)

    except Exception:
        return error("Schedule creation failed", 500)