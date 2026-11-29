import json

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import engine
from app.models import Citation, Document, Finding


SOURCE_NAMES = ("URLhaus", "MalwareBazaar", "Feodo Tracker", "SSLBL")
FINDING_TITLE = "Multi-source risk assessment"
LEGACY_URLHAUS_TITLE = "URLhaus source-based risk assessment"


def assess_record(source: str, metadata: dict) -> tuple[str, list[str]]:
    """Return a source-based triage level and its observed evidence."""

    indicators = []

    if source == "URLhaus":
        threat = metadata.get("threat")
        tags = metadata.get("tags") or []
        status = str(metadata.get("url_status") or "unknown").lower()

        if threat:
            indicators.append(f"Source-reported threat: {threat}")
        if tags:
            indicators.append(f"Source-reported tags: {tags}")
        if status != "unknown":
            indicators.append(f"Source-reported URL status: {status}")

        if threat and status == "online":
            return "high", indicators
        if threat or tags or status == "online":
            return "medium", indicators

    elif source == "MalwareBazaar":
        signature = metadata.get("signature")
        tags = metadata.get("tags") or []
        sha256 = metadata.get("sha256_hash")
        file_type = metadata.get("file_type")

        if signature:
            indicators.append(f"Source-reported signature: {signature}")
        if tags:
            indicators.append(f"Source-reported tags: {tags}")
        if sha256:
            indicators.append("SHA-256 sample hash is recorded")
        if file_type:
            indicators.append(f"Source-reported file type: {file_type}")

        if signature or tags:
            return "high", indicators
        if sha256 or file_type:
            return "medium", indicators

    elif source == "Feodo Tracker":
        malware = metadata.get("malware")
        status = str(metadata.get("status") or "unknown").lower()
        last_online = metadata.get("last_online")
        ip_address = metadata.get("ip_address")

        if malware:
            indicators.append(f"Source-reported malware family: {malware}")
        if status != "unknown":
            indicators.append(f"Source-reported C2 status: {status}")
        if last_online:
            indicators.append(f"Source-reported last online: {last_online}")
        if ip_address:
            indicators.append(f"Listed IP address: {ip_address}")

        if malware and status == "online":
            return "high", indicators
        if malware or status == "online":
            return "medium", indicators

    elif source == "SSLBL":
        reason = str(metadata.get("reason") or "").strip()
        sha1 = metadata.get("sha1")
        listing_date = metadata.get("listing_date")

        if reason:
            indicators.append(f"Source-reported listing reason: {reason}")
        if sha1:
            indicators.append("SHA-1 certificate fingerprint is recorded")
        if listing_date:
            indicators.append(f"Source-reported listing date: {listing_date}")

        reason_lower = reason.lower()
        if any(term in reason_lower for term in ("c&c", "c2", "command and control")):
            return "high", indicators
        if reason or sha1:
            return "medium", indicators

    return "unrated", indicators


def assess_multi_source_risk() -> dict:
    stats = {
        "documents_checked": 0,
        "findings_created": 0,
        "existing_findings_skipped": 0,
        "documents_skipped": 0,
        "by_source": {},
        "by_risk_level": {"high": 0, "medium": 0, "unrated": 0},
    }

    with Session(engine) as session:
        with session.begin():
            documents = session.scalars(
                select(Document)
                .where(Document.source_name.in_(SOURCE_NAMES))
                .order_by(Document.id)
            ).all()

            existing_ids = set(
                session.scalars(
                    select(Finding.document_id).where(
                        Finding.title.in_(
                            (FINDING_TITLE, LEGACY_URLHAUS_TITLE)
                        )
                    )
                ).all()
            )

            for document in documents:
                stats["documents_checked"] += 1
                source = document.source_name

                source_stats = stats["by_source"].setdefault(
                    source,
                    {"checked": 0, "created": 0, "skipped": 0},
                )
                source_stats["checked"] += 1

                if document.id in existing_ids:
                    stats["existing_findings_skipped"] += 1
                    source_stats["skipped"] += 1
                    continue

                metadata = document.raw_metadata or {}
                if not isinstance(metadata, dict):
                    stats["documents_skipped"] += 1
                    source_stats["skipped"] += 1
                    continue

                risk_level, indicators = assess_record(source, metadata)

                if not indicators:
                    stats["documents_skipped"] += 1
                    source_stats["skipped"] += 1
                    continue

                evidence = {
                    "assessment_type": "source_based_triage",
                    "source": source,
                    "source_url": document.source_url,
                    "external_id": document.external_id,
                    "risk_level": risk_level,
                    "observed_indicators": indicators,
                    "source_metadata": metadata,
                    "limitations": (
                        "This assessment reflects source-reported feed "
                        "metadata only. It does not establish compromise, "
                        "execution, victim impact, attribution, or current "
                        "reachability."
                    ),
                }

                finding = Finding(
                    document_id=document.id,
                    title=FINDING_TITLE,
                    description=(
                        f"{source} record {document.external_id or document.id} "
                        f"contains the following source-reported indicators: "
                        f"{'; '.join(indicators)}. "
                        f"Rule-based triage level: {risk_level}. "
                        "This is investigative evidence, not confirmation "
                        "of compromise, malware execution, or attribution."
                    ),
                    finding_type="evidence",
                    confidence=None,
                    risk_level=risk_level,
                )
                session.add(finding)
                session.flush()

                session.add(
                    Citation(
                        finding_id=finding.id,
                        document_id=document.id,
                        quoted_text=json.dumps(
                            evidence, ensure_ascii=False, default=str
                        ),
                    )
                )

                existing_ids.add(document.id)
                stats["findings_created"] += 1
                source_stats["created"] += 1
                stats["by_risk_level"][risk_level] += 1

    return stats


# Backward compatibility for existing imports.
def assess_urlhaus_risk() -> dict:
    return assess_multi_source_risk()
