# 📦 Serverless ETL Pipeline on AWS  

A **serverless, event-driven ETL pipeline** built using **AWS S3, Lambda, SQS, and Step Functions**.  
It ingests raw CSV files, transforms them (uppercase headers, trims fields, drops extra columns), and saves curated data for downstream analytics.  

---

## ✨ Features  
- 🪣 **S3 Buckets** → Raw (input) + Curated (output)  
- 📬 **SQS Queue** → Buffers file events, adds reliability & fault-tolerance  
- ⚡ **AWS Lambda Functions**  
  - `OnS3Enqueue` → triggered by file upload, sends message to SQS  
  - `SqsBatchReceive` → consumes messages, passes them into Step Functions  
  - `TransformLoad` → cleans CSV and saves into curated bucket  
- 🔄 **Step Functions** → orchestrates workflow, retries, error handling  
- 🛡️ **Dead Letter Queue (DLQ)** → captures failed events for debugging  

---

## 🏗️ Architecture Diagram  

```mermaid
flowchart TD
    A[SFTP/Upload CSV] -->|File Upload| B[Raw S3 Bucket]
    B -->|S3 Event| C[Lambda: OnS3Enqueue]
    C -->|Send Msg| D[SQS Queue]
    D -->|Trigger| E[Step Functions]
    E --> F[Lambda: SqsBatchReceive]
    F --> G[Lambda: TransformLoad]
    G -->|Curated File| H[Curated S3 Bucket]
    E -->|On Error| I[Dead Letter Queue]
