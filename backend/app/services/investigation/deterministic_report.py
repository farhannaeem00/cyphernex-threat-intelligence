import json
from collections import Counter, defaultdict
from typing import Any


SOURCE_FIELDS = {
    "URLhaus": [
        "id", "host", "url", "url_status", "threat",
        "tags", "reporter", "blacklists",
    ],
    "MalwareBazaar": [
        "sha256_hash", "sha1_hash", "md5_hash",
        "signature", "file_type", "first_seen",
        "last_seen", "tags",
    ],
    "Feodo Tracker": [
        "ip_address", "port", "status",
        "hostname", "malware", "first_seen",
        "last_online",
    ],
    "SSLBL": [
        "sha1", "listing_date", "reason",
    ],
}


def _parse_payload(item: dict[str, Any]) -> dict[str, Any]:
    for key in ("chunk_text", "quoted_text", "content"):
        value = item.get(key)
        if not isinstance(value, str):
            continue

        try:
            parsed = json.loads(value)
            if isinstance(parsed, dict):
                return parsed
        except (ValueError, TypeError):
            pass

    return {}


def _source_name(item: dict[str, Any]) -> str:
    return str(item.get("source") or item.get("source_name") or "Unknown")


def _value(payload: dict, key: str) -> str:
    value = payload.get(key)
    if value is None or value == "":
        return "Not provided"
    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False)
    return str(value)


def _extract_indicators(payload: dict, source: str) -> list[dict]:
    fields = {
        "URLhaus": {
            "url": "url",
            "host": "hostname",
        },
        "MalwareBazaar": {
            "sha256_hash": "sha256",
            "sha1_hash": "sha1",
            "md5_hash": "md5",
        },
        "Feodo Tracker": {
            "ip_address": "ip",
            "hostname": "hostname",
        },
        "SSLBL": {
            "sha1": "sha1",
        },
    }.get(source, {})

    indicators = []

    for field, indicator_type in fields.items():
        value = payload.get(field)
        if not value:
            continue

        if isinstance(value, str):
            indicators.append({
                "type": indicator_type,
                "value": value.strip().lower(),
            })

    return indicators


def build_deterministic_report(evidence: list[dict]) -> str:
    if not evidence:
        return (
            "## Investigation summary\n\n"
            "No evidence was retrieved. No conclusions can be drawn."
        )

    parsed_records = []

    for index, item in enumerate(evidence, start=1):
        source = _source_name(item)
        payload = _parse_payload(item)

        parsed_records.append({
            "ref": f"S{index}",
            "source": source,
            "title": item.get("title") or item.get("document_title") or "Untitled record",
            "source_url": item.get("source_url") or "",
            "payload": payload,
            "indicators": _extract_indicators(payload, source),
        })

    source_counts = Counter(record["source"] for record in parsed_records)

    lines = [
        "## Executive summary",
        "",
        f"Retrieved **{len(parsed_records)} evidence records** "
        f"from **{len(source_counts)} source(s)**.",
        "",
        "The following findings describe source-reported observations. "
        "They do not independently establish compromise, malware execution, "
        "victim impact, common ownership, or campaign attribution.",
        "",
        "### Retrieved evidence by source",
        "",
    ]

    for source, count in sorted(source_counts.items()):
        lines.append(f"- **{source}:** {count} record(s)")

    lines.extend([
        "",
        "## Observed evidence",
        "",
    ])

    for record in parsed_records:
        source = record["source"]
        payload = record["payload"]
        fields = SOURCE_FIELDS.get(source)

        lines.extend([
            f"### [{record['ref']}] {source} — {record['title']}",
            "",
        ])

        if not payload:
            lines.append(
                "Source payload could not be parsed from the retrieved passage."
            )
        else:
            for field in fields or sorted(payload.keys()):
                if field in payload:
                    lines.append(f"- **{field}:** {_value(payload, field)}")

        if record["source_url"]:
            lines.append(f"- **Source URL:** {record['source_url']}")

        lines.append("")

    lines.extend([
        "## Indicator observations",
        "",
        "Indicators are normalized and compared only within the same "
        "indicator type.",
        "",
    ])

    indicator_sources = defaultdict(set)

    for record in parsed_records:
        for indicator in record["indicators"]:
            key = (indicator["type"], indicator["value"])
            indicator_sources[key].add(record["source"])

    for (indicator_type, value), sources in sorted(indicator_sources.items()):
        lines.append(
            f"- **{indicator_type}:** `{value}` — observed in "
            f"{', '.join(sorted(sources))}"
        )

    if not indicator_sources:
        lines.append("No supported indicators could be extracted.")

    exact_overlaps = [
        (indicator_type, value, sources)
        for (indicator_type, value), sources in indicator_sources.items()
        if len(sources) > 1
    ]

    lines.extend([
        "",
        "## Exact cross-source indicator overlaps",
        "",
    ])

    if exact_overlaps:
        for indicator_type, value, sources in sorted(exact_overlaps):
            lines.append(
                f"- **{indicator_type}:** `{value}` appears in "
                f"{', '.join(sorted(sources))}."
            )
    else:
        lines.append(
            "No exact cross-source indicator overlap was identified "
            "among the retrieved records and matching indicator types. "
            "This does not establish that no overlap exists in the full dataset."
        )

    lines.extend([
        "",
        "## Evidence gaps and limitations",
        "",
    ])

    expected_sources = set(SOURCE_FIELDS)
    missing_sources = expected_sources - set(source_counts)

    if missing_sources:
        lines.append(
            "- Sources not represented in retrieved evidence: "
            + ", ".join(sorted(missing_sources))
            + ". Their absence from this result is not evidence of absence "
            "from the database."
        )

    lines.extend([
        "- Retrieval results may represent only a subset of the stored records.",
        "- Different indicator types must not be compared as exact matches.",
        "- Shared indicators do not independently prove common ownership "
        "or coordinated activity.",
        "- Feed observations may be historical and do not establish "
        "current reachability or malicious activity.",
        "- Analyst verification is required before treating inferred "
        "relationships as confirmed facts.",
        "",
    ])

    return "\n".join(lines)