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
    try:
        response = table.scan()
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
