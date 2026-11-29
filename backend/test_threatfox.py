import json
import urllib.request
import http.client
from app.db.session import settings

payload = json.dumps({"query": "get_iocs", "days": 1}).encode()

request = urllib.request.Request(
    "https://threatfox-api.abuse.ch/api/v1/",
    data=payload,
    headers={
        "Auth-Key": settings.URLHAUS_AUTH_KEY,
        "Content-Type": "application/json",
        "Accept": "application/json",
        "Accept-Encoding": "identity",
        "Connection": "close",
    },
    method="POST",
)

try:
    with urllib.request.urlopen(request, timeout=120) as response:
        raw = response.read()
except http.client.IncompleteRead as exc:
    raw = exc.partial
    print("Incomplete response detected.")

print("Partial bytes:", len(raw))
print("First 500 characters:")
print(raw[:500].decode("utf-8", errors="replace"))
print("\nLast 500 characters:")
print(raw[-500:].decode("utf-8", errors="replace"))

with open("threatfox_partial.json", "wb") as f:
    f.write(raw)

try:
    data = json.loads(raw)
    records = data.get("data")
    print("\nJSON is valid.")
    print("API status:", data.get("query_status"))
    print("IOC count:", len(records) if isinstance(records, list) else records)
except json.JSONDecodeError as exc:
    print("\nJSON is incomplete or invalid:", exc)
