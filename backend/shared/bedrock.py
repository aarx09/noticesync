import boto3
from config import AWS_REGION, BEDROCK_MODEL_ID


def generate_response(prompt):

    client = boto3.client(
        "bedrock-runtime",
        region_name=AWS_REGION
    )

    response = client.converse(
        modelId=BEDROCK_MODEL_ID,
        messages=[
            {
                "role": "user",
                "content": [
                    {"text": prompt}
                ]
            }
        ],
        inferenceConfig={
            "maxTokens": 1024,
            "temperature": 0.1
        }
    )

    return response["output"]["message"]["content"][0]["text"]