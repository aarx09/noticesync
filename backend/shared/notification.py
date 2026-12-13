import json
from urllib.parse import urlparse

import requests
from pywebpush import webpush, WebPushException

from shared.authorization import can_view_notice


ALLOWED_PUSH_HOSTS = {
    "fcm.googleapis.com",
    "updates.push.services.mozilla.com",
    "web.push.apple.com"
}


# Identify the intended recipients
def get_target_user_ids(notice, users):

    if notice.get("status") != "approved":
        return []

    recipients = set()

    for user in users:

        user_id = user.get("userId")

        if not user_id:
            continue

        user_groups = user.get("groupIds", [])

        if can_view_notice(user_groups, notice):
            recipients.add(user_id)

    return sorted(recipients)


# Generate notification content
def build_notification(notice, reminder=False):

    if notice.get("status") != "approved":
        raise ValueError("Notice is not approved")

    title = notice["title"]

    if reminder:
        title = f"Reminder: {title}"

    return {
        "title": title,
        "body": "Open NoticeSync to view the notice.",
        "noticeId": notice["noticeId"],
        "type": notice.get("type", "GENERAL"),
        "eventCategory": notice.get(
            "eventCategory", "NORMAL"
        ),
        "dateTime": notice.get("dateTime"),
        "tag": f"notice-{notice['noticeId']}"
    }


# Convert notification to JSON
def encode_notification(payload):

    return json.dumps(
        payload,
        ensure_ascii=False
    )


# Validate browser push destination
def validate_push_endpoint(endpoint):

    if not isinstance(endpoint, str):
        raise ValueError("Invalid push endpoint")

    parsed = urlparse(endpoint)

    if (
        parsed.scheme != "https"
        or parsed.hostname not in ALLOWED_PUSH_HOSTS
        or parsed.username
        or parsed.password
        or parsed.port not in (None, 443)
    ):
        raise ValueError("Invalid push endpoint")


# Prevent redirects to untrusted destinations
class PushSession(requests.Session):

    def request(self, method, url, **kwargs):

        validate_push_endpoint(url)

        kwargs["allow_redirects"] = False

        return super().request(
            method, url, **kwargs
        )


# Deliver notification to browser
def send_web_push(
    subscription,
    payload,
    vapid_private_key,
    vapid_subject
):

    validate_push_endpoint(
        subscription["endpoint"]
    )

    try:

        with PushSession() as session:

            response = webpush(
                subscription_info=subscription,
                data=encode_notification(payload),
                vapid_private_key=vapid_private_key,
                vapid_claims={
                    "sub": vapid_subject
                },
                ttl=300,
                timeout=10,
                requests_session=session
            )

        return {
            "success": 200 <= response.status_code < 300,
            "expired": False,
            "statusCode": response.status_code
        }

    except WebPushException as error:

        status = (
            error.response.status_code
            if error.response is not None
            else None
        )

        return {
            "success": False,
            "expired": status in (404, 410),
            "statusCode": status
        }

    except requests.RequestException:

        return {
            "success": False,
            "expired": False,
            "statusCode": None
        }