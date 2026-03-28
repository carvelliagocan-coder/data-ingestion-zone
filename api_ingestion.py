"""
api_ingestion.py
----------------
Fetches current weather data for New York City from the Open-Meteo free API
and writes the JSON response to the /api/ directory in each of three S3 buckets.

Author: Carvellia Gocan
Course: [Course Name & Number]
Date: March 28, 2026

Dependencies:
    pip3 install requests boto3

References:
    - Open-Meteo API: https://open-meteo.com/en/docs
    - Boto3 S3 docs: https://boto3.amazonaws.com/v1/documentation/api/latest/reference/services/s3.html
"""

import json
import requests
import boto3
from datetime import datetime

# ── Configuration ──────────────────────────────────────────────────────────────

# Free weather API — no key required
API_URL = (
    "https://api.open-meteo.com/v1/forecast"
    "?latitude=40.7128&longitude=-74.0060&current_weather=true"
)

# The three S3 storage containers
S3_BUCKET_NAMES = [
    "data-ingest-bucket-1-855299",
    "data-ingest-bucket-2-855299",
    "data-ingest-bucket-3-855299",
]

AWS_REGION = "us-east-1"


# ── Main ───────────────────────────────────────────────────────────────────────

def main():
    # Build the timestamped filename: HHMM_MMDDYYYY.txt
    now = datetime.now()
    filename = f"{now.strftime('%H%M')}_{now.strftime('%m%d%Y')}.txt"

    # Call the API and format the JSON response
    print(f"[INFO] Fetching data from: {API_URL}")
    response = requests.get(API_URL, timeout=30)
    response.raise_for_status()
    data = json.dumps(response.json(), indent=2)
    print(f"[INFO] Received {len(data)} bytes")

    # Write to all three S3 buckets under the /api/ prefix
    s3 = boto3.client("s3", region_name=AWS_REGION)
    for bucket in S3_BUCKET_NAMES:
        s3.put_object(
            Bucket=bucket,
            Key=f"api/{filename}",
            Body=data.encode("utf-8"),
            ContentType="text/plain",
        )
        print(f"[SUCCESS] Written to s3://{bucket}/api/{filename}")

    print("\n[DONE] api_ingestion.py completed successfully.")


if __name__ == "__main__":
    main()
