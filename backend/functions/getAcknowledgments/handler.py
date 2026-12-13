from boto3.dynamodb.conditions import Key

from shared.authorization import (
    require_permission,
    require_group_access,
    UnauthorizedError,
    ForbiddenError
)
from shared.database import get_item, query_items
from shared.response import success, error


def lambda_handler(event, context):

    try:
        user, permissions = require_permission(
            event, "trackAcknowledgements"
        )

        params = event.get(
            "queryStringParameters"
        ) or {}

        notice_id = params.get("noticeId")

        try:
            version = int(params.get("version", 1))

        except (ValueError, TypeError):
            return error("Invalid version", 400)

        if not notice_id or version < 1:
            return error("Invalid notice information", 400)

        notice = get_item(
            "notices",
            {
                "noticeId": notice_id,
                "version": version
            }
        )

        if not notice:
            return error("Notice not found", 404)

        require_group_access(
            permissions,
            notice["audienceGroups"]
        )

        records = query_items(
            "acknowledgements",

            KeyConditionExpression=Key(
                "noticeId#version"
            ).eq(f"{notice_id}#{version}")
        )

        return success({
            "noticeId": notice_id,
            "version": version,
            "totalAcknowledged": len(records),
            "acknowledgements": records
        })

    except UnauthorizedError as exc:
        return error(str(exc), 401)

    except ForbiddenError as exc:
        return error(str(exc), 403)

    except Exception:
        return error("Unable to retrieve acknowledgements", 500)