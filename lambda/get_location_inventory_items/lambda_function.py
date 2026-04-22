import json
import boto3
from boto3.dynamodb.conditions import Key
from decimal import Decimal

dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table("Inventory")

# GSI name must match what you created in DynamoDB
LOCATION_INDEX_NAME = "LocationIndex"


def _decimal_to_float(item):
    for k, v in item.items():
        if isinstance(v, Decimal):
            item[k] = float(v)
    return item


def lambda_handler(event, context):
    # Expecting path parameter: /location/{id}
    path_params = event.get("pathParameters") or {}
    location_id = path_params.get("id")

    if not location_id:
        return {
            "statusCode": 400,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": "location id is required"})
        }

    try:
        response = table.query(
            IndexName=LOCATION_INDEX_NAME,
            KeyConditionExpression=Key("location_id").eq(int(location_id))
        )
        items = response.get("Items", [])

        items = [_decimal_to_float(i) for i in items]

        return {
            "statusCode": 200,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps(items)
        }
    except Exception as e:
        return {
            "statusCode": 500,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": str(e)})
        }
