
import math
import re
from collections import defaultdict

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.session import engine
from app.models import Document, DocumentChunk
from app.services.rag.embeddings import OllamaEmbeddingService


SOURCE_ALIASES = {
    "malwarebazaar": "MalwareBazaar",
    "feodo tracker": "Feodo Tracker",
    "sslbl": "SSLBL",
    "urlhaus": "URLhaus",
}


def _cosine(a: list[float], b: list[float]) -> float:
    if len(a) != len(b) or not a:
        return 0.0

    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))

    return dot / (na * nb) if na and nb else 0.0


def _requested_sources(query: str) -> list[str]:
    normalized = query.lower()
    requested = []

    for alias, source_name in SOURCE_ALIASES.items():
        pattern = r"(?<![a-z0-9])" + re.escape(alias) + r"(?![a-z0-9])"

        if re.search(pattern, normalized):
            requested.append(source_name)

    return requested


def retrieve_evidence(
    query: str,
    limit: int = 6,
    document_ids: list[int] | None = None,
) -> list[dict]:
    """Hybrid retrieval with balanced results for explicitly requested sources."""

    query = query.strip()

    if not query:
        raise ValueError("query cannot be empty")

    if not 1 <= limit <= 20:
        raise ValueError("limit must be between 1 and 20")

    requested_sources = _requested_sources(query)

    query_vector = OllamaEmbeddingService().embed_query(query)

    tokens = {
        t.lower().strip(".,:;!?()[]{}'\"")
        for t in query.split()
        if len(t) > 2
    }

    with Session(engine) as session:
        stmt = (
            select(DocumentChunk, Document)
            .join(Document, Document.id == DocumentChunk.document_id)
        )

        if document_ids:
            stmt = stmt.where(Document.id.in_(document_ids))

        # Explicitly requested sources are the only sources searched.
        if requested_sources:
            stmt = stmt.where(Document.source_name.in_(requested_sources))

        rows = session.execute(stmt).all()

    scored = []

    for chunk, doc in rows:
        vector = chunk.embedding

        semantic = (
            _cosine(query_vector, vector)
            if isinstance(vector, list)
            else 0.0
        )

        body_tokens = {
            t.lower().strip(".,:;!?()[]{}'\"")
            for t in chunk.content.split()
        }

        lexical = len(tokens & body_tokens) / max(1, len(tokens))

        score = 0.82 * max(0.0, semantic) + 0.18 * lexical

        scored.append((score, chunk, doc))

    scored.sort(key=lambda item: item[0], reverse=True)

    if requested_sources:
        # Rank independently within each requested source.
        buckets = defaultdict(list)

        for item in scored:
            buckets[item[2].source_name].append(item)

        # Round-robin selection prevents one source dominating the result.
        selected = []
        positions = {source: 0 for source in requested_sources}

        while len(selected) < limit:
            added = False

            for source in requested_sources:
                position = positions[source]
                candidates = buckets[source]

                if position < len(candidates):
                    selected.append(candidates[position])
                    positions[source] += 1
                    added = True

                    if len(selected) >= limit:
                        break

            if not added:
                break
    else:
        selected = scored[:limit]

    return [
        {
            "source_id": f"S{idx}",
            "chunk_id": chunk.id,
            "document_id": doc.id,
            "document_title": doc.title,
            "source_name": doc.source_name,
            "source_url": doc.source_url,
            "external_id": doc.external_id,
            "published_at": (
                doc.published_at.isoformat()
                if doc.published_at
                else None
            ),
            "chunk_text": chunk.content,
            "start_offset": chunk.start_offset,
            "end_offset": chunk.end_offset,
            "score": round(float(score), 6),
        }
        for idx, (score, chunk, doc) in enumerate(selected, start=1)
    ]
