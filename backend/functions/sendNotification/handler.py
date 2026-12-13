import json
import boto3

from boto3.dynamodb.conditions import Key

from config import AWS_REGION, VAPID_SECRET_NAME

from shared.database import (
    get_table,
    query_items
)

from shared.notification import (
    get_target_user_ids,
    build_notification,
    send_web_push
)

from shared.response import success, error


def lambda_handler(event, context):

    try:

        # Internal Lambda only, not a public API.
        if "requestContext" in event:
            return error("Direct API access forbidden", 403)

        notice_id = event.get("noticeId")
        version = event.get("version")

        versions = query_items(
            "notices",
            KeyConditionExpression=Key(
                "noticeId"
            ).eq(notice_id),
            ConsistentRead=True
        )

        approved = [
            item for item in versions
            if item.get("status") == "approved"
        ]

        if not approved:
            return error("No approved notice", 404)

        notice = max(
            approved,
            key=lambda item: item["version"]
        )

        if notice["version"] != version:
            return success({
                "message": "Outdated notification skipped"
            })

        users = []
        params = {}

        while True:

            result = get_table("users").scan(**params)

            users.extend(result.get("Items", []))

            if not result.get("LastEvaluatedKey"):
                break

            params["ExclusiveStartKey"] = (
                result["LastEvaluatedKey"]
            )

        recipients = get_target_user_ids(
            notice, users
        )

        secrets = boto3.client(
            "secretsmanager",
            region_name=AWS_REGION
        )

        secret = json.loads(
            secrets.get_secret_value(
                SecretId=VAPID_SECRET_NAME
            )["SecretString"]
        )

        payload = build_notification(
            notice,
            reminder=event.get("reminder", False)
        )

        delivered = 0
        failed = 0

        for user_id in recipients:

            subscriptions = query_items(
                "browser_notifications",
                KeyConditionExpression=Key(
                    "userId"
                ).eq(user_id)
            )

            for record in subscriptions:

                result = send_web_push(
                    record["subscription"],
                    payload,
                    secret["privateKey"],
                    secret["subject"]
                )

                if result["success"]:
                    delivered += 1
                else:
                    failed += 1

        return success({
            "recipients": len(recipients),
            "delivered": delivered,
            "failed": failed
        })

    except Exception:
        return error("Notification delivery failed", 500)