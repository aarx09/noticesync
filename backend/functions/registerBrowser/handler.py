from datetime import datetime, timezone

from shared.authorization import (
    get_current_user,
    UnauthorizedError,
    ForbiddenError
)
from shared.database import create_item
from shared.notification import validate_push_endpoint
from shared.validation import (
    parse_body,
    validate_string,
    ValidationError
)
from shared.response import success, error


def lambda_handler(event, context):

    try:
        user = get_current_user(event)

        body = parse_body(event)

        endpoint = validate_string(
            body.get("endpoint"),
            "endpoint",
            2048
        )

        validate_push_endpoint(endpoint)

        keys = body.get("keys")

        if not isinstance(keys, dict):
            return error("Subscription keys required", 400)

        subscription = {
            "endpoint": endpoint,
            "keys": {
                "p256dh": validate_string(
                    keys.get("p256dh"), "p256dh", 256
                ),
                "auth": validate_string(
                    keys.get("auth"), "auth", 128
                )
            }
        }

        create_item(
            "browser_notifications",
            {
                "userId": user["userId"],
                "endpoint": endpoint,
                "subscription": subscription,
                "registeredAt": datetime.now(
                    timezone.utc
                ).isoformat()
            }
        )

        return success({
            "message": "Browser registered successfully"
        }, 201)

    except UnauthorizedError as exc:
        return error(str(exc), 401)

    except ForbiddenError as exc:
        return error(str(exc), 403)

    except (ValidationError, ValueError) as exc:
        return error(str(exc), 400)

    except Exception:
        return error("Browser registration failed", 500)