
import csv
import io
import re
from datetime import datetime

import httpx


SSLBL_CERT_FEED_URL = (
    "https://sslbl.abuse.ch/blacklist/sslblacklist.csv"
)


def fetch_sslbl_certificates() -> list[dict]:
    response = httpx.get(
        SSLBL_CERT_FEED_URL,
        headers={"Accept": "text/csv"},
        timeout=45.0,
        follow_redirects=True,
    )
    response.raise_for_status()

    records = []

    for row in csv.reader(io.StringIO(response.text)):
        if len(row) < 3:
            continue

        listing_date, fingerprint, reason = [
            value.strip() for value in row[:3]
        ]

        # Ignore comments, headers and malformed fingerprints.
        if not re.fullmatch(r"[a-fA-F0-9]{40}", fingerprint):
            continue

        try:
            published_at = datetime.strptime(
                listing_date, "%Y-%m-%d %H:%M:%S"
            )
        except ValueError:
            continue

        records.append({
            "listing_date": published_at.isoformat(),
            "sha1": fingerprint.lower(),
            "reason": reason,
        })

    return records


def test_sslbl_connection() -> None:
    records = fetch_sslbl_certificates()

    print("SSLBL connection successful.")
    print("Certificate records received:", len(records))

    if records:
        print("Sample SHA1:", records[0]["sha1"])
        print("Reason:", records[0]["reason"])
        print("Listing date:", records[0]["listing_date"])
