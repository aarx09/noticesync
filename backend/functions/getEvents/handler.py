from datetime import datetime, timezone

from shared.authorization import (
    get_current_user,
    can_view_notice,
    UnauthorizedError,
    ForbiddenError
)
from shared.database import get_table
from shared.validation import validate_datetime
from shared.response import success, error


def lambda_handler(event, context):

    try:
        user = get_current_user(event)

        table = get_table("notices")

        latest = {}
        params = {"ConsistentRead": True}

        while True:

            result = table.scan(**params)

            for notice in result.get("Items", []):

                if notice.get("status") != "approved":
                    continue

                notice_id = notice["noticeId"]
                previous = latest.get(notice_id)

                if (
                    previous is None
                    or notice["version"] > previous["version"]
                ):
                    latest[notice_id] = notice

            if not result.get("LastEvaluatedKey"):
                break

            params["ExclusiveStartKey"] = (
                result["LastEvaluatedKey"]
            )

        now = datetime.now(timezone.utc)

        events = [
            notice
            for notice in latest.values()

            if notice.get("dateTime")

            and can_view_notice(
                user.get("groupIds", []),
                notice
            )

            and validate_datetime(
                notice["dateTime"]
            ) > now
        ]

        events.sort(
            key=lambda item: validate_datetime(
                item["dateTime"]
            )
        )

        return success(events)

    except UnauthorizedError as exc:
        return error(str(exc), 401)

    except ForbiddenError as exc:
        return error(str(exc), 403)

    except Exception:
        return error("Unable to retrieve events", 500)