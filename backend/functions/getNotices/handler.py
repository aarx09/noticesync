from shared.database import get_table
from shared.authorization import (
    get_current_user,
    can_view_notice,
    UnauthorizedError,
    ForbiddenError
)
from shared.response import success, error


def lambda_handler(event, context):

    try:
        user = get_current_user(event)

        user_groups = user.get("groupIds", [])

        table = get_table("notices")

        notices = []
        params = {"ConsistentRead": True}

        while True:

            result = table.scan(**params)

            notices.extend(
                result.get("Items", [])
            )

            last_key = result.get(
                "LastEvaluatedKey"
            )

            if not last_key:
                break

            params["ExclusiveStartKey"] = last_key

        latest_notices = {}

        for notice in notices:

            if notice.get("status") != "approved":
                continue

            notice_id = notice["noticeId"]

            previous = latest_notices.get(notice_id)

            if (
                previous is None
                or notice["version"] > previous["version"]
            ):
                latest_notices[notice_id] = notice

        visible_notices = [
            notice
            for notice in latest_notices.values()
            if can_view_notice(user_groups, notice)
        ]

        visible_notices.sort(
            key=lambda item: item.get("createdAt", ""),
            reverse=True
        )

        return success(visible_notices)

    except UnauthorizedError as exc:
        return error(str(exc), 401)

    except ForbiddenError as exc:
        return error(str(exc), 403)

    except Exception:
        return error("Unable to retrieve notices", 500)