import time

import httpx

from app.db.session import settings


THREATFOX_API_URL = "https://threatfox-api.abuse.ch/api/v1/"

MAX_RETRIES = 3

# Transient HTTP statuses worth retrying (rate limit + server-side errors)
RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}


def fetch_recent_iocs(days: int = 1) -> dict:
    """
    Fetch recent ThreatFox IOCs without writing to the database.

    Uses a short initial time window and retries transient
    network/protocol failures.
    """

    if not 1 <= days <= 7:
        raise ValueError("days must be between 1 and 7")

    if not settings.URLHAUS_AUTH_KEY:
        raise RuntimeError("Missing abuse.ch Auth-Key in backend .env")

    headers = {
        "Auth-Key": settings.URLHAUS_AUTH_KEY,
        "Accept": "application/json",
    }

    payload = {
        "query": "get_iocs",
        "days": days,
    }

    last_error = None

    with httpx.Client(
        timeout=httpx.Timeout(90.0, connect=20.0),
        follow_redirects=True,
    ) as client:

        for attempt in range(1, MAX_RETRIES + 1):
            try:
                response = client.post(
                    THREATFOX_API_URL,
                    headers=headers,
                    json=payload,
                )

                response.raise_for_status()
                data = response.json()

                if not isinstance(data, dict):
                    raise RuntimeError(
                        "ThreatFox returned an unexpected response format."
                    )

                status = data.get("query_status")

                if status not in {"ok", "no_result", "no_results"}:
                    raise RuntimeError(
                        f"ThreatFox returned status: {status}"
                    )

                return data

            except httpx.TransportError as exc:
                last_error = exc

                if attempt == MAX_RETRIES:
                    break

                wait_seconds = attempt * 3

                print(
                    f"ThreatFox connection interrupted. "
                    f"Retry {attempt}/{MAX_RETRIES - 1} "
                    f"in {wait_seconds} seconds..."
                )

                time.sleep(wait_seconds)

            except httpx.HTTPStatusError as exc:
                status_code = exc.response.status_code

                if (
                    status_code in RETRYABLE_STATUS_CODES
                    and attempt < MAX_RETRIES
                ):
                    last_error = exc
                    wait_seconds = attempt * 3

                    print(
                        f"ThreatFox HTTP {status_code}. "
                        f"Retry {attempt}/{MAX_RETRIES - 1} "
                        f"in {wait_seconds} seconds..."
                    )

                    time.sleep(wait_seconds)
                    continue

                raise RuntimeError(
                    f"ThreatFox HTTP error: {status_code}"
                ) from exc

            except ValueError as exc:
                raise RuntimeError(
                    "ThreatFox returned an invalid JSON response."
                ) from exc

    raise RuntimeError(
        f"ThreatFox request failed after {MAX_RETRIES} attempts: "
        f"{last_error}"
    ) from last_error


def test_threatfox_connection() -> None:
    """Test ThreatFox authentication and IOC retrieval."""

    data = fetch_recent_iocs(days=1)
    records = data.get("data")

    # On "no_result", ThreatFox may return a string message instead of a list
    if not isinstance(records, list):
        records = []

    print("\nThreatFox connection successful.")
    print(f"API status: {data.get('query_status')}")
    print(f"Records received: {len(records)}")

    if records:
        latest = records[0]

        print(f"Latest IOC ID: {latest.get('id')}")
        print(f"IOC: {latest.get('ioc')}")
        print(f"IOC type: {latest.get('ioc_type')}")
        print(f"Threat type: {latest.get('threat_type')}")
        print(f"Malware: {latest.get('malware_printable')}")