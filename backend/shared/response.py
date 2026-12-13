import json
from decimal import Decimal


def json_serializer(value):
    if isinstance(value, Decimal):
        if value == value.to_integral_value():
            return int(value)
        return float(value)

    raise TypeError("Object is not JSON serializable")


def response(status_code, data):

    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json"
        },
        "body": json.dumps(
            data,
            default=json_serializer
        )
    }


def success(data, status_code=200):
    return response(status_code, {
        "success": True,
        "data": data
    })


def error(message, status_code=400):
    return response(status_code, {
        "success": False,
        "message": message
    })