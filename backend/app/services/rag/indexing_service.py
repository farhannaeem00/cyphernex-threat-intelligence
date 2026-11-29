import hashlib

from sqlalchemy import delete, select, text
from sqlalchemy.orm import Session

from app.db.session import engine
from app.models import Document, DocumentChunk
from app.services.rag.chunking import chunk_text
from app.services.rag.embeddings import OllamaEmbeddingService


# A PostgreSQL session-level lock shared by all backend workers.
INDEXING_LOCK_KEY = 742019261125


def index_documents(
    document_ids: list[int] | None = None,
    batch_size: int = 16,
) -> dict:
    """Safely and incrementally index documents using BGE-M3."""

    if not 1 <= batch_size <= 64:
        raise ValueError("batch_size must be between 1 and 64")

    lock_connection = engine.connect()
    lock_acquired = False

    try:
        lock_acquired = bool(
            lock_connection.execute(
                text("SELECT pg_try_advisory_lock(:key)"),
                {"key": INDEXING_LOCK_KEY},
            ).scalar_one()
        )
        lock_connection.commit()

        if not lock_acquired:
            return {
                "status": "already_running",
                "message": "Another indexing operation is already running.",
                "documents_checked": 0,
                "documents_indexed": 0,
                "documents_skipped_existing": 0,
                "chunks_created": 0,
                "documents_skipped_empty": 0,
            }

        embedder = OllamaEmbeddingService()

        stats = {
            "status": "completed",
            "documents_checked": 0,
            "documents_indexed": 0,
            "documents_skipped_existing": 0,
            "chunks_created": 0,
            "documents_skipped_empty": 0,
        }

        with Session(engine) as session:
            statement = select(Document).order_by(Document.id)

            if document_ids:
                statement = statement.where(
                    Document.id.in_(document_ids)
                )

            docs = session.scalars(statement).all()

            for doc in docs:
                stats["documents_checked"] += 1

                content = doc.content or ""

                if not content.strip():
                    stats["documents_skipped_empty"] += 1
                    continue

                chunks = chunk_text(content)

                if not chunks:
                    stats["documents_skipped_empty"] += 1
                    continue

                current = session.scalars(
                    select(DocumentChunk)
                    .where(DocumentChunk.document_id == doc.id)
                    .order_by(DocumentChunk.chunk_index)
                ).all()

                # Skip documents whose chunks are already correctly indexed.
                if (
                    current
                    and len(current) == len(chunks)
                    and all(
                        existing.chunk_index == chunk.chunk_index
                        and existing.content_sha256
                        == hashlib.sha256(
                            chunk.text.encode("utf-8")
                        ).hexdigest()
                        and existing.embedding_model == embedder.model
                        and existing.embedding is not None
                        for existing, chunk in zip(current, chunks)
                    )
                ):
                    stats["documents_skipped_existing"] += 1
                    continue

                vectors = []

                for offset in range(0, len(chunks), batch_size):
                    batch = chunks[offset:offset + batch_size]
                    vectors.extend(
                        embedder.embed_documents(
                            [chunk.text for chunk in batch]
                        )
                    )

                if len(vectors) != len(chunks):
                    raise RuntimeError(
                        f"Embedding count mismatch for document {doc.id}"
                    )

                # Replace only this document's outdated chunks.
                session.execute(
                    delete(DocumentChunk).where(
                        DocumentChunk.document_id == doc.id
                    )
                )

                for chunk, vector in zip(chunks, vectors):
                    session.add(
                        DocumentChunk(
                            document_id=doc.id,
                            chunk_index=chunk.chunk_index,
                            content=chunk.text,
                            start_offset=chunk.start_offset,
                            end_offset=chunk.end_offset,
                            embedding=vector,
                            embedding_model=embedder.model,
                            content_sha256=hashlib.sha256(
                                chunk.text.encode("utf-8")
                            ).hexdigest(),
                        )
                    )

                # Commit one document at a time for resumability.
                session.commit()

                stats["documents_indexed"] += 1
                stats["chunks_created"] += len(chunks)

        return stats

    finally:
        if lock_acquired:
            try:
                lock_connection.execute(
                    text("SELECT pg_advisory_unlock(:key)"),
                    {"key": INDEXING_LOCK_KEY},
                )
                lock_connection.commit()
            finally:
                lock_connection.close()
        else:
            lock_connection.close()
