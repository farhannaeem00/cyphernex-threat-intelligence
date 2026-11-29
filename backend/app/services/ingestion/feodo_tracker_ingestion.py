
import hashlib
import json
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.db.session import engine
from app.integrations.feodo_tracker_client import fetch_feodo_iocs
from app.models.document import Document
from app.models.indicator import Indicator
from app.models.document_indicator import DocumentIndicator


SOURCE_NAME = "Feodo Tracker"


def parse_source_datetime(value):
    if not value:
        return None

    try:
        parsed = datetime.fromisoformat(
            str(value).replace("Z", "+00:00")
        )
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=timezone.utc)
        return parsed
    except (ValueError, TypeError):
        return None


def ingest_feodo_tracker_records():
    records = fetch_feodo_iocs()

    stats = {
        "records_received": len(records),
        "documents_created": 0,
        "documents_skipped": 0,
        "indicators_created": 0,
        "indicator_links_created": 0,
        "records_skipped_invalid": 0,
    }

    with Session(engine) as db:
        for record in records:
            ip_address = record.get("ip_address")

            if not ip_address:
                stats["records_skipped_invalid"] += 1
                continue

            port = str(record.get("port") or "unknown")
            external_id = f"{ip_address}:{port}"

            content = json.dumps(
                record,
                sort_keys=True,
                default=str,
            )

            content_hash = hashlib.sha256(
                content.encode("utf-8")
            ).hexdigest()

            document_stmt = (
                insert(Document)
                .values(
                    source_name=SOURCE_NAME,
                    external_id=external_id,
                    title=f"Feodo Tracker C2 {external_id}",
                    original_filename=f"feodo_{ip_address}_{port}.json",
                    file_type="feodo_tracker_ioc",
                    content=content,
                    sha256_hash=content_hash,
                    status="ingested",
                    source_url=(
                        "https://feodotracker.abuse.ch/"
                    ),
                    published_at=parse_source_datetime(
                        record.get("first_seen")
                    ),
                    retrieved_at=datetime.now(timezone.utc),
                    raw_metadata=record,
                )
                .on_conflict_do_nothing(
                    constraint="uq_documents_source_external_id"
                )
                .returning(Document.id)
            )

            document_id = db.execute(
                document_stmt
            ).scalar_one_or_none()

            if document_id is not None:
                stats["documents_created"] += 1
            else:
                stats["documents_skipped"] += 1

                document_id = db.execute(
                    select(Document.id).where(
                        Document.source_name == SOURCE_NAME,
                        Document.external_id == external_id,
                    )
                ).scalar_one()

            indicator_data = {
                "indicator_type": "ip",
                "value": ip_address,
                "normalized_value": ip_address.lower(),
            }

            indicator_stmt = (
                insert(Indicator)
                .values(**indicator_data)
                .on_conflict_do_nothing(
                    constraint="uq_indicators_type_normalized_value"
                )
                .returning(Indicator.id)
            )

            indicator_id = db.execute(
                indicator_stmt
            ).scalar_one_or_none()

            if indicator_id is not None:
                stats["indicators_created"] += 1
            else:
                indicator_id = db.execute(
                    select(Indicator.id).where(
                        Indicator.indicator_type == "ip",
                        Indicator.normalized_value
                        == ip_address.lower(),
                    )
                ).scalar_one()

            link_stmt = (
                insert(DocumentIndicator)
                .values(
                    document_id=document_id,
                    indicator_id=indicator_id,
                )
                .on_conflict_do_nothing(
                    constraint="uq_document_indicators_document_indicator"
                )
                .returning(DocumentIndicator.id)
            )

            created_link_id = db.execute(
                link_stmt
            ).scalar_one_or_none()

            if created_link_id is not None:
                stats["indicator_links_created"] += 1

        db.commit()

    return stats
