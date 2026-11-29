
import ipaddress

import httpx


FEODO_TRACKER_FEED_URL = (
    "https://feodotracker.abuse.ch/downloads/ipblocklist.json"
)


def fetch_feodo_iocs() -> list[dict]:
    """Fetch and validate Feodo Tracker botnet C2 indicators."""

    response = httpx.get(
        FEODO_TRACKER_FEED_URL,
        headers={"Accept": "application/json"},
        timeout=30.0,
        follow_redirects=True,
    )

    response.raise_for_status()

    data = response.json()

    if not isinstance(data, list):
        raise ValueError("Unexpected Feodo Tracker response format.")

    valid_records = []

    for record in data:
        if not isinstance(record, dict):
            continue

        ip_address = record.get("ip_address")

        if not ip_address:
            continue

        try:
            ipaddress.ip_address(ip_address)
        except ValueError:
            continue

        valid_records.append(record)

    return valid_records


def test_feodo_tracker_connection() -> None:
    records = fetch_feodo_iocs()

    print("Feodo Tracker connection successful.")
    print("Records received:", len(records))

    if records:
        print("Sample IP:", records[0].get("ip_address"))
        print("Port:", records[0].get("port"))
        print("Malware:", records[0].get("malware"))
        print("Status:", records[0].get("status"))
