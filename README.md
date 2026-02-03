# AWS Serverless Energy Analytics Platform

This project demonstrates the design and implementation of a **serverless data analytics pipeline** using AWS services to query large CSV datasets directly from cloud storage without loading them into a traditional database.

The system was designed as part of a cloud computing coursework project to enable non-technical users to analyze historical energy consumption trends.

---

## Problem Statement

Municipal energy departments often store historical energy consumption data in flat CSV files, making it difficult for non-technical users to query insights such as:
- Monthly peak energy usage
- Average hourly consumption
- Highest consumption days in history

The goal was to design a **cost-efficient, serverless analytics system** that allows querying this data directly using SQL.

---

## Architecture Overview

**Services Used:**
- **Amazon S3** – Storage for raw CSV datasets and query results
- **AWS Glue** – Data cataloging and schema inference
- **Amazon Athena** – Serverless SQL queries on CSV data
- **AWS Lambda** – Orchestrates query execution
- **API Gateway** – Exposes query endpoints to a frontend

---

## Data Flow

1. Raw energy consumption CSV files are uploaded to an S3 bucket.
2. AWS Glue crawlers catalog the dataset and infer schema.
3. Amazon Athena queries the data directly from S3 using SQL.
4. AWS Lambda triggers Athena queries programmatically.
5. Query results are returned via REST APIs to the frontend.

---

## Sample Athena Queries

### Monthly Peak Load
```sql
SELECT
    substr(datetime, 6, 2) AS month,
    MAX(aep_mw) AS peak_load
FROM "green_pulse_db"."green_pulse_raw_data_aashiq" 
WHERE substr(datetime, 1, 4) = '2017'
GROUP BY substr(datetime, 6, 2)
ORDER BY month;
```
