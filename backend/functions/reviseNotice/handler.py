from datetime import datetime, timezone

from boto3.dynamodb.conditions import Key
from botocore.exceptions import ClientError

from shared.authorization import (
    require_permission,
    require_group_access,
    UnauthorizedError,
    ForbiddenError
)
from shared.database import query_items, get_table
from shared.validation import (
    parse_body,
    validate_notice,
    validate_string,
    ValidationError
)
from shared.response import success, error


def lambda_handler(event, context):

    try:
        user, permissions = require_permission(
            event, "revise"
        )

        body = parse_body(event)

        notice_id = validate_string(
            body.get("noticeId"), "noticeId"
        )

        versions = query_items(
            "notices",
            KeyConditionExpression=Key(
                "noticeId"
            ).eq(notice_id),
            ConsistentRead=True
        )

        if not versions:
            return error("Notice not found", 404)

        approved = [
            item for item in versions
            if item.get("status") == "approved"
        ]

        if not approved:
            return error("No approved version exists", 409)

        previous = max(
            approved,
            key=lambda item: item["version"]
        )

        require_group_access(
            permissions,
            previous["audienceGroups"]
        )

        if any(
            item.get("status") == "draft"
            for item in versions
        ):
            return error("A revision is already pending", 409)

        updated = validate_notice(body)

        require_group_access(
            permissions,
            updated["audienceGroups"]
        )

        changes = {}

        fields = {
            "title", "type", "description",
            "dateTime", "endDateTime", "venue",
            "eventCategory", "audienceGroups"
        }

        for field in fields:

            if previous.get(field) != updated.get(field):

                changes[field] = {
                    "previous": previous.get(field),
                    "updated": updated.get(field)
                }

        if not changes:
            return error("No changes detected", 400)

        new_version = int(max(
            item["version"] for item in versions
        )) + 1

        updated.update({
            "noticeId": notice_id,
            "version": new_version,
            "status": "draft",
            "changes": changes,
            "submittedBy": user["userId"],
            "createdAt": datetime.now(
                timezone.utc
            ).isoformat()
        })

        get_table("notices").put_item(
            Item=updated,
            ConditionExpression=(
                "attribute_not_exists(noticeId)"
            )
        )

        return success(updated, 201)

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
            return error("Version already exists", 409)

        return error("Revision failed", 500)

    except Exception:
        return error("Revision failed", 500)