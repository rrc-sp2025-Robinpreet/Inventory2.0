import json
import boto3

dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table("Inventory")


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
        response = table.delete_item(
            Key={
                "item_id": item_id,
                "location_id": int(location_id)
            },
            ReturnValues="ALL_OLD"
        )

        if "Attributes" not in response:
            return {
                "statusCode": 404,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({"error": "Item not found"})
            }

        return {
            "statusCode": 200,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"message": "Item deleted"})
        }
    except Exception as e:
        return {
            "statusCode": 500,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({"error": str(e)})
        }
