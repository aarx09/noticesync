import os

# AWS configuration
AWS_REGION = os.getenv("AWS_REGION", "ap-south-1")

# Amazon Bedrock
BEDROCK_MODEL_ID = os.getenv(
    "BEDROCK_MODEL_ID",
    "amazon.nova-pro-v1:0"
)

# DynamoDB tables
TABLES = {
    "users": os.getenv("USERS_TABLE", "NoticeSync-Users"),
    "notices": os.getenv("NOTICES_TABLE", "NoticeSync-Notices"),
    "groups": os.getenv("GROUPS_TABLE", "NoticeSync-Groups"),
    "permissions": os.getenv(
        "PERMISSIONS_TABLE", "NoticeSync-Permissions"
    ),
    "browser_notifications": os.getenv(
        "BROWSER_NOTIFICATIONS_TABLE",
        "NoticeSync-BrowserNotifications"
    ),
    "acknowledgements": os.getenv(
        "ACKNOWLEDGEMENTS_TABLE",
        "NoticeSync-Acknowledgements"
    ),
    "staff_schedules": os.getenv(
        "STAFF_SCHEDULES_TABLE",
        "NoticeSync-StaffSchedules"
    ),
    "event_info": os.getenv(
        "EVENT_INFO_TABLE",
        "NoticeSync-EventInfo"
    )
}

# S3 document storage
NOTICE_BUCKET = os.getenv("NOTICE_BUCKET", "")

# User roles
ROLES = {
    "STUDENT": "Student",
    "TEACHING_STAFF": "Faculty",
    "NON_TEACHING_STAFF": "Rep"
}

# Notification policies (minutes)
NOTIFICATION_POLICIES = {
    "NORMAL": {
        "notificationFrequency": 60,
        "notificationLeadTime": 60
    },
    "URGENT": {
        "notificationFrequency": 60,
        "notificationLeadTime": 180
    }
}

# Notification configuration
NOTIFICATION_LAMBDA_ARN = os.getenv(
    "NOTIFICATION_LAMBDA_ARN", ""
)

SCHEDULER_ROLE_ARN = os.getenv(
    "SCHEDULER_ROLE_ARN", ""
)

# Web Push configuration
VAPID_PUBLIC_KEY = os.getenv("VAPID_PUBLIC_KEY", "")
VAPID_SECRET_NAME = os.getenv("VAPID_SECRET_NAME", "")