import json
import base64

from datetime import datetime


class ValidationError(Exception):
    pass


# Parse incoming API request
def parse_body(event):

    body = event.get("body")

    if body is None:
        raise ValidationError("Request body is missing")

    try:
        if event.get("isBase64Encoded"):
            body = base64.b64decode(
                body, validate=True
            ).decode("utf-8")

        if isinstance(body, str):
            body = json.loads(body)

    except (ValueError, TypeError):
        raise ValidationError("Invalid request body")

    if not isinstance(body, dict):
        raise ValidationError("Expected a JSON object")

    return body


# Validate required fields
def require_fields(data, fields):

    for field in fields:

        value = data.get(field)

        if value is None:
            raise ValidationError(
                f"{field} is required"
            )

        if isinstance(value, str) and not value.strip():
            raise ValidationError(
                f"{field} cannot be empty"
            )


# Validate text
def validate_string(value, field, max_length=500):

    if not isinstance(value, str):
        raise ValidationError(
            f"{field} must be a string"
        )

    value = value.strip()

    if not value:
        raise ValidationError(
            f"{field} cannot be empty"
        )

    if len(value) > max_length:
        raise ValidationError(
            f"{field} exceeds maximum length"
        )

    return value


# Validate date and time
def validate_datetime(value):

    if not isinstance(value, str):
        raise ValidationError("Invalid dateTime")

    try:
        parsed = datetime.fromisoformat(
            value.replace("Z", "+00:00")
        )
    except ValueError:
        raise ValidationError(
            "Use ISO 8601 dateTime format"
        )

    if parsed.utcoffset() is None:
        raise ValidationError(
            "dateTime must include a timezone"
        )

    return parsed


# Validate event urgency
def validate_event_category(category):

    if category not in ("NORMAL", "URGENT"):
        raise ValidationError(
            "eventCategory must be NORMAL or URGENT"
        )

    return category


# Validate audience groups
def validate_groups(groups):

    if not isinstance(groups, list) or not groups:
        raise ValidationError(
            "At least one audience group is required"
        )

    return list(dict.fromkeys(
        validate_string(group, "groupId", 200)
        for group in groups
    ))


# Validate structured notice
def validate_notice(data, require_schedule=False):

    require_fields(
        data,
        [
            "title",
            "type",
            "description",
            "audienceGroups"
        ]
    )

    notice = {
        "title": validate_string(
            data["title"], "title", 200
        ),

        "type": validate_string(
            data["type"], "type", 100
        ),

        "description": validate_string(
            data["description"], "description", 10000
        ),

        "audienceGroups": validate_groups(
            data["audienceGroups"]
        )
    }

    # Validate scheduling information
    if require_schedule:
        require_fields(
            data,
            ["dateTime", "eventCategory"]
        )

    if data.get("dateTime") is not None:
        start = validate_datetime(data["dateTime"])

        notice["dateTime"] = start.isoformat()

    if data.get("endDateTime") is not None:

        if "dateTime" not in notice:
            raise ValidationError(
                "Start dateTime is required"
            )

        end = validate_datetime(data["endDateTime"])

        start = validate_datetime(notice["dateTime"])

        if end <= start:
            raise ValidationError(
                "End time must be after start time"
            )

        notice["endDateTime"] = end.isoformat()

    # Support room and venue fields
    venue = data.get("venue", data.get("room"))

    if venue is not None:
        notice["venue"] = validate_string(
            venue, "venue", 200
        )

    if data.get("eventCategory") is not None:
        notice["eventCategory"] = validate_event_category(
            data["eventCategory"]
        )

    return notice