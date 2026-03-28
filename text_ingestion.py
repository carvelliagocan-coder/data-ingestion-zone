"""
text_ingestion.py
-----------------
Scrapes the Wikipedia article on Cloud Computing, strips all HTML tags
using BeautifulSoup, and writes the clean plain text to the /text/
directory in each of three S3 buckets.

Author: Carvellia Gocan
Course: [Course Name & Number]
Date: March 28, 2026

Dependencies:
    pip3 install requests boto3 beautifulsoup4 lxml

References:
    - BeautifulSoup docs: https://www.crummy.com/software/BeautifulSoup/bs4/doc/
    - Real Python scraping guide: https://realpython.com/beautiful-soup-web-scraper-python/
    - Boto3 S3 docs: https://boto3.amazonaws.com/v1/documentation/api/latest/reference/services/s3.html
"""

import re
import requests
import boto3
from datetime import datetime
from bs4 import BeautifulSoup

# ── Configuration ──────────────────────────────────────────────────────────────

# Public Wikipedia page to scrape — no login required
SCRAPE_URL = "https://en.wikipedia.org/wiki/Cloud_computing"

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

    # Fetch the web page
    print(f"[INFO] Scraping: {SCRAPE_URL}")
    headers = {"User-Agent": "DataIngestionBot/1.0 (class project)"}
    response = requests.get(SCRAPE_URL, headers=headers, timeout=30)
    response.raise_for_status()

    # Parse HTML and remove noise elements
    soup = BeautifulSoup(response.text, "lxml")
    for tag in soup(["script", "style", "nav", "footer"]):
        tag.decompose()  # removes the tag and all its contents

    # Extract plain text and clean up excessive blank lines
    raw_text = soup.get_text(separator="\n")
    clean_text = re.sub(r"\n{3,}", "\n\n", raw_text).strip()
    print(f"[INFO] Extracted {len(clean_text)} characters of clean text")

    # Write to all three S3 buckets under the /text/ prefix
    s3 = boto3.client("s3", region_name=AWS_REGION)
    for bucket in S3_BUCKET_NAMES:
        s3.put_object(
            Bucket=bucket,
            Key=f"text/{filename}",
            Body=clean_text.encode("utf-8"),
            ContentType="text/plain",
        )
        print(f"[SUCCESS] Written to s3://{bucket}/text/{filename}")

    print("\n[DONE] text_ingestion.py completed successfully.")


if __name__ == "__main__":
    main()
