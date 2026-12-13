import boto3

from config import AWS_REGION, TABLES


# Establish DynamoDB connection
dynamodb = boto3.resource(
    "dynamodb",
    region_name=AWS_REGION
)


# Retrieve a DynamoDB table
def get_table(table_name):
    return dynamodb.Table(TABLES[table_name])


# CREATE
def create_item(table_name, item):
    table = get_table(table_name)

    return table.put_item(
        Item=item
    )


# READ
def get_item(table_name, key):
    table = get_table(table_name)

    response = table.get_item(
        Key=key,
        ConsistentRead=True
    )

    return response.get("Item")


# UPDATE
def update_item(
    table_name,
    key,
    update_expression,
    expression_values,
    expression_names=None
):
    table = get_table(table_name)

    params = {
        "Key": key,
        "UpdateExpression": update_expression,
        "ExpressionAttributeValues": expression_values,
        "ReturnValues": "ALL_NEW"
    }

    if expression_names:
        params["ExpressionAttributeNames"] = expression_names

    response = table.update_item(**params)

    return response.get("Attributes")


# DELETE
def delete_item(table_name, key):
    table = get_table(table_name)

    return table.delete_item(
        Key=key
    )


# QUERY
def query_items(table_name, **kwargs):
    table = get_table(table_name)

    items = []

    while True:
        response = table.query(**kwargs)

        items.extend(
            response.get("Items", [])
        )

        if "LastEvaluatedKey" not in response:
            break

        kwargs["ExclusiveStartKey"] = (
            response["LastEvaluatedKey"]
        )

    return items