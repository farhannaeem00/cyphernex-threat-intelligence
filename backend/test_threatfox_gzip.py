import json
import gzip
import urllib.request
from app.db.session import settings

payload = json.dumps({"query": "get_iocs", "days": 1}).encode()

request = urllib.request.Request(
    "https://threatfox-api.abuse.ch/api/v1/",
    data=payload,
    headers={
        "Auth-Key": settings.URLHAUS_AUTH_KEY,
        "Content-Type": "application/json",
        "Accept": "application/json",
        "Accept-Encoding": "gzip",
    },
    method="POST",
)

try:
    with urllib.request.urlopen(request, timeout=120) as response:
        print("HTTP:", response.status)
        print("Encoding:", response.headers.get("Content-Encoding"))
        raw = response.read()

    if response.headers.get("Content-Encoding") == "gzip":
        raw = gzip.decompress(raw)

    data = json.loads(raw)
    print("JSON: valid")
    print("API status:", data.get("query_status"))
    print("IOC count:", len(data.get("data") or []))

except Exception as exc:
    print(type(exc).__name__ + ":", exc)
