import os, json
import boto3

sqs = boto3.client('sqs')

QUEUE_URL = os.environ['QUEUE_URL']
RAW_BUCKET = os.environ.get('RAW_BUCKET', '')

def lambda_handler(event, context):
    """
    Trigger: s3:ObjectCreated:*
    For each new S3 object, enqueue a message to SQS with {bucket, key}.
    """
    enqueued = 0
    for rec in event.get('Records', []):
        s3 = rec.get('s3', {})
        bucket = s3.get('bucket', {}).get('name')
        key = s3.get('object', {}).get('key')
        if bucket and key:
            body = json.dumps({"bucket": bucket, "key": key})
            sqs.send_message(QueueUrl=QUEUE_URL, MessageBody=body)
            enqueued += 1
    return {"enqueued": enqueued}