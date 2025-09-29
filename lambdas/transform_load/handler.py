import os, io, csv, boto3

s3 = boto3.client('s3')
RAW_BUCKET = os.environ['RAW_BUCKET']
CURATED_BUCKET = os.environ['CURATED_BUCKET']

def lambda_handler(event, context):
    """
    Input (from SQS message body):
      { "bucket": "<raw-bucket>", "key": "raw/<filename>.csv" }

    Transform:
      - Read CSV from raw bucket/key
      - Keep the first 5 columns (or all if fewer)
      - Uppercase headers, trim whitespace
    Output:
      s3://<curated-bucket>/curated/<filename>.csv
    """
    bucket = event['bucket']
    key = event['key']

    # 1) Download raw CSV
    resp = s3.get_object(Bucket=bucket, Key=key)
    lines = resp['Body'].read().decode('utf-8').splitlines()
    reader = csv.DictReader(lines)
    headers = reader.fieldnames or []
    keep = headers[:5]  # limit to first 5 columns for demo

    # 2) Transform rows
    out_rows = []
    for row in reader:
        out_rows.append({h.upper(): (row.get(h) or "").strip() for h in keep})

    # 3) Serialize CSV to memory
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=[h.upper() for h in keep])
    writer.writeheader()
    for r in out_rows:
        writer.writerow(r)

    # 4) Write curated CSV
    fname = key.split('/')[-1]
    out_key = f"curated/{fname}"
    s3.put_object(Bucket=CURATED_BUCKET, Key=out_key, Body=buf.getvalue().encode('utf-8'))

    return {"curated_key": out_key, "rows": len(out_rows)}