import json
import boto3
from decimal import Decimal

dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table("Inventory")


def _decimal_to_float(item):
    for k, v in item.items():
        if isinstance(v, Decimal):
            item[k] = float(v)
    return item


def lambda_handler(event, context):
    # Expecting path parameter: /item/{id}?location_id=123
    path_params = event.get("pathParameters") or {}
    query_params = event.get("queryStringParameters") or {}

    item_id = path_params.get("id")
    location_id = query_params.get("location_id")

    if not item_id or not location_id:
        return {
            "statusCode": 400,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": "item_id and location_id required"})
        }

    try:
        response = table.get_item(
            Key={
                "item_id": item_id,
                "location_id": int(location_id)
            }
        )
        item = response.get("Item")

        if not item:
            return {
                "statusCode": 404,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({"error": "Item not found"})
            }

        item = _decimal_to_float(item)

        return {
            "statusCode": 200,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps(item)
        }
    except Exception as e:
        return {
            "statusCode": 500,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": str(e)})
        }
