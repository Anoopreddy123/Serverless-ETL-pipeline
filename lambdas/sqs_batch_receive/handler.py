import os, json, boto3

sqs = boto3.client('sqs')
QUEUE_URL = os.environ['QUEUE_URL']

def lambda_handler(event, context):
    # If called with {"delete": true, "receipt_handles": [...]}, delete messages
    if event.get('delete'):
        handles = event.get('receipt_handles', [])
        entries = [{"Id": str(i), "ReceiptHandle": h} for i, h in enumerate(handles)]
        if entries:
            sqs.delete_message_batch(QueueUrl=QUEUE_URL, Entries=entries)
        return {"deleted": len(entries)}

    # Otherwise, receive up to 5 messages
    resp = sqs.receive_message(
        QueueUrl=QUEUE_URL,
        MaxNumberOfMessages=5,
        WaitTimeSeconds=1,
        VisibilityTimeout=60
    )
    msgs = resp.get('Messages', [])
    if not msgs:
        return {}

    items = [json.loads(m['Body']) for m in msgs]
    receipt_handles = [m['ReceiptHandle'] for m in msgs]
    return {"items": items, "receipt_handles": receipt_handles}