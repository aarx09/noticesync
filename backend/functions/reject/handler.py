from datetime import datetime, timezone
from botocore.exceptions import ClientError

from shared.authorization import (
    require_permission,
    require_group_access,
    UnauthorizedError,
    ForbiddenError
)
from shared.database import get_item, get_table
from shared.validation import (
    parse_body,
    validate_string,
    ValidationError
)
from shared.response import success, error


def lambda_handler(event, context):

    try:
        user, permissions = require_permission(
            event, "reject"
        )

        body = parse_body(event)

        notice_id = validate_string(
            body.get("noticeId"), "noticeId"
        )

        version = body.get("version")

        if type(version) is not int or version < 1:
            return error("Invalid version", 400)

        reason = validate_string(
            body.get("reason"), "reason", 1000
        )

        key = {
            "noticeId": notice_id,
            "version": version
        }

        notice = get_item("notices", key)

        if not notice:
            return error("Notice not found", 404)

        require_group_access(
            permissions, notice["audienceGroups"]
        )

        result = get_table("notices").update_item(
            Key=key,

            UpdateExpression=(
                "SET #s = :rejected, "
                "rejectionReason = :reason, "
                "rejectedBy = :user, "
                "rejectedAt = :time"
            ),

            ConditionExpression="#s = :draft",

            ExpressionAttributeNames={
                "#s": "status"
            },

            ExpressionAttributeValues={
                ":draft": "draft",
                ":rejected": "rejected",
                ":reason": reason,
                ":user": user["userId"],
                ":time": datetime.now(
                    timezone.utc
                ).isoformat()
            },

            ReturnValues="ALL_NEW"
        )

        return success(result["Attributes"])

    except UnauthorizedError as exc:
        return error(str(exc), 401)

    except ForbiddenError as exc:
        return error(str(exc), 403)

    except ValidationError as exc:
        return error(str(exc), 400)

    except ClientError as exc:

        if exc.response["Error"]["Code"] == (
            "ConditionalCheckFailedException"
        ):
            return error("Only drafts can be rejected", 409)

        return error("Rejection failed", 500)

    except Exception:
        return error("Rejection failed", 500)