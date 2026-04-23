import json
import boto3
import time
import uuid
from decimal import Decimal

dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table("Inventory")


def generate_ulid():
    # Simple ULID-like: time-based prefix + random suffix
    return f"{int(time.time() * 1000):013d}{uuid.uuid4().hex[:13]}"


def lambda_handler(event, context):
    # Expecting API Gateway proxy event with JSON body
    if "body" not in event or event["body"] is None:
        return {
            "statusCode": 400,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": "Request body is required"})
        }

    try:
        body = json.loads(event["body"])
    except json.JSONDecodeError:
        return {
            "statusCode": 400,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": "Invalid JSON"})
        }

    required_fields = [
        "item_name",
        "item_description",
        "item_qty_on_hand",
        "item_price",
        "location_id"
    ]

    missing = [f for f in required_fields if f not in body]
    if missing:
        return {
            "statusCode": 400,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": f"Missing: {', '.join(missing)}"})
        }

    try:
        item = {
            "item_id": generate_ulid(),
            "location_id": int(body["location_id"]),
            "item_name": body["item_name"],
            "item_description": body["item_description"],
            "item_qty_on_hand": int(body["item_qty_on_hand"]),
            "item_price": Decimal(str(body["item_price"]))
        }

        table.put_item(Item=item)

        # Convert Decimal back to float for JSON response
        item_response = {
            **item,
            "item_price": float(item["item_price"])
        }

        return {
            "statusCode": 201,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps(item_response)
        }
    except Exception as e:
        return {
            "statusCode": 500,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": str(e)})
        }
