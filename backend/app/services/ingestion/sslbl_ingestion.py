
import hashlib
import json
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.db.session import engine
from app.integrations.sslbl_client import fetch_sslbl_certificates
from app.models.document import Document
from app.models.indicator import Indicator
from app.models.document_indicator import DocumentIndicator


SOURCE_NAME = "SSLBL"
SOURCE_URL = "https://sslbl.abuse.ch/blacklist/"
BATCH_SIZE = 500


def ingest_sslbl_records() -> dict:
    records = fetch_sslbl_certificates()

    stats = {
        "records_received": len(records),
        "documents_created": 0,
        "documents_skipped": 0,
        "indicators_created": 0,
        "indicator_links_created": 0,
        "records_skipped_invalid": 0,
    }

    retrieved_at = datetime.now(timezone.utc)

    # Validate and prepare records, avoiding duplicate fingerprints.
    prepared = {}

    for record in records:
        fingerprint = record.get("sha1", "").strip().lower()

        if len(fingerprint) != 40:
            stats["records_skipped_invalid"] += 1
            continue

        try:
            published_at = datetime.fromisoformat(record["listing_date"])
        except (ValueError, KeyError, TypeError):
            stats["records_skipped_invalid"] += 1
            continue

        content = json.dumps(record, sort_keys=True)
        content_hash = hashlib.sha256(
            content.encode("utf-8")
        ).hexdigest()

        prepared[fingerprint] = {
            "source_name": SOURCE_NAME,
            "external_id": fingerprint,
            "title": f"SSLBL Malicious Certificate {fingerprint}",
            "original_filename": f"sslbl_{fingerprint}.json",
            "file_type": "sslbl_certificate",
            "content": content,
            "sha256_hash": content_hash,
            "status": "ingested",
            "source_url": SOURCE_URL,
            "published_at": published_at,
            "retrieved_at": retrieved_at,
            "raw_metadata": record,
        }

    fingerprints = list(prepared.keys())

    with Session(engine) as db:
        for start in range(0, len(fingerprints), BATCH_SIZE):
            batch = fingerprints[start:start + BATCH_SIZE]
            document_values = [prepared[fp] for fp in batch]

            # Bulk insert documents.
            inserted_documents = db.execute(
                insert(Document)
                .values(document_values)
                .on_conflict_do_nothing(
                    constraint="uq_documents_source_external_id"
                )
                .returning(Document.external_id)
            ).scalars().all()

            stats["documents_created"] += len(inserted_documents)
            stats["documents_skipped"] += (
                len(batch) - len(inserted_documents)
            )

            # Retrieve document IDs, including previously existing documents.
            document_rows = db.execute(
                select(Document.external_id, Document.id).where(
                    Document.source_name == SOURCE_NAME,
                    Document.external_id.in_(batch),
                )
            ).all()

            document_ids = {
                external_id: document_id
                for external_id, document_id in document_rows
            }

            # Bulk insert SHA-1 indicators.
            indicator_values = [
                {
                    "indicator_type": "sha1",
                    "value": fp,
                    "normalized_value": fp,
                }
                for fp in batch
            ]

            inserted_indicators = db.execute(
                insert(Indicator)
                .values(indicator_values)
                .on_conflict_do_nothing(
                    constraint="uq_indicators_type_normalized_value"
                )
                .returning(Indicator.normalized_value)
            ).scalars().all()

            stats["indicators_created"] += len(inserted_indicators)

            # Retrieve indicator IDs, including existing indicators.
            indicator_rows = db.execute(
                select(
                    Indicator.normalized_value,
                    Indicator.id,
                ).where(
                    Indicator.indicator_type == "sha1",
                    Indicator.normalized_value.in_(batch),
                )
            ).all()

            indicator_ids = {
                fingerprint: indicator_id
                for fingerprint, indicator_id in indicator_rows
            }

            # Prepare and bulk insert document-indicator relationships.
            link_values = []

            for fingerprint in batch:
                document_id = document_ids.get(fingerprint)
                indicator_id = indicator_ids.get(fingerprint)

                if document_id is not None and indicator_id is not None:
                    link_values.append({
                        "document_id": document_id,
                        "indicator_id": indicator_id,
                    })

            if link_values:
                inserted_links = db.execute(
                    insert(DocumentIndicator)
                    .values(link_values)
                    .on_conflict_do_nothing(
                        constraint="uq_document_indicators_document_indicator"
                    )
                    .returning(DocumentIndicator.id)
                ).scalars().all()

                stats["indicator_links_created"] += len(inserted_links)

        db.commit()

    return stats
