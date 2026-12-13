from uuid import uuid4
from datetime import datetime, timezone

from shared.authorization import (
    require_permission,
    require_group_access,
    UnauthorizedError,
    ForbiddenError
)
from shared.validation import (
    parse_body,
    validate_notice,
    ValidationError
)
from shared.database import create_item
from shared.response import success, error


def lambda_handler(event, context):

    try:
        user, permissions = require_permission(
            event, "submit"
        )

        body = parse_body(event)
        notice = validate_notice(body)

        require_group_access(
            permissions,
            notice["audienceGroups"]
        )

        notice.update({
            "noticeId": str(uuid4()),
            "version": 1,
            "status": "draft",
            "submittedBy": user["userId"],
            "createdAt": datetime.now(
                timezone.utc
            ).isoformat()
        })

        create_item("notices", notice)

        return success(notice, 201)

    except UnauthorizedError as exc:
        return error(str(exc), 401)

    except ForbiddenError as exc:
        return error(str(exc), 403)

    except ValidationError as exc:
        return error(str(exc), 400)

    except Exception:
        return error("Notice submission failed", 500)