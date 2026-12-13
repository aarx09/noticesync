from datetime import datetime, timezone

from shared.authorization import (
    get_current_user,
    can_view_notice,
    UnauthorizedError,
    ForbiddenError
)
from shared.database import get_item, get_table
from shared.validation import (
    parse_body,
    ValidationError
)
from shared.response import success, error


def lambda_handler(event, context):

    try:
        user = get_current_user(event)

        body = parse_body(event)

        notice_id = body.get("noticeId")
        version = body.get("version")

        if (
            not isinstance(notice_id, str)
            or not notice_id
            or type(version) is not int
            or version < 1
        ):
            return error("Invalid noticeId or version", 400)

        notice = get_item(
            "notices",
            {
                "noticeId": notice_id,
                "version": version
            }
        )

        if not notice:
            return error("Notice not found", 404)

        if not can_view_notice(
            user.get("groupIds", []),
            notice
        ):
            return error("Access denied", 403)

        result = get_table(
            "acknowledgements"
        ).update_item(

            Key={
                "noticeId#version": f"{notice_id}#{version}",
                "userId": user["userId"]
            },

            UpdateExpression=(
                "SET noticeId = :notice, "
                "#v = :version, "
                "acknowledgedAt = "
                "if_not_exists(acknowledgedAt, :time)"
            ),

            ExpressionAttributeNames={
                "#v": "version"
            },

            ExpressionAttributeValues={
                ":notice": notice_id,
                ":version": version,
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

    except Exception:
        return error("Acknowledgement failed", 500)