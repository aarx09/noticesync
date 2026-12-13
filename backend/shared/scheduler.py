from datetime import datetime, timedelta, timezone

from shared.validation import (
    validate_datetime,
    validate_event_category
)


REMINDER_INTERVALS = {
    "NORMAL": [1],
    "URGENT": [3, 2, 1]
}


# Calculate reminder timings
def calculate_reminders(event_datetime, category):

    category = validate_event_category(category)

    event_time = validate_datetime(event_datetime)

    reminders = []

    for hours in REMINDER_INTERVALS[category]:

        reminder_time = event_time - timedelta(hours=hours)

        reminders.append({
            "hoursBefore": hours,
            "scheduledTime": reminder_time.astimezone(
                timezone.utc
            ).isoformat()
        })

    return reminders


# Generate reminder schedules for approved notices
def build_reminder_schedules(notice, now=None):

    if notice.get("status") != "approved":
        return []

    if not notice.get("dateTime"):
        return []

    if now is None:
        now = datetime.now(timezone.utc)

    category = notice.get(
        "eventCategory",
        "NORMAL"
    )

    reminders = calculate_reminders(
        notice["dateTime"],
        category
    )

    schedules = []

    for reminder in reminders:

        scheduled_time = validate_datetime(
            reminder["scheduledTime"]
        )

        # Do not schedule reminders in the past
        if scheduled_time <= now:
            continue

        schedules.append({
            "noticeId": notice["noticeId"],
            "version": notice.get("version", 1),
            "eventCategory": category,
            "hoursBefore": reminder["hoursBefore"],
            "scheduledTime": reminder["scheduledTime"],
            "status": "PENDING"
        })

    return schedules