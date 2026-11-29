
from fastapi import APIRouter, HTTPException, Query
from sqlalchemy import and_, desc, func, or_, select
from sqlalchemy.orm import Session

from app.db.session import engine
from app.models import Document, Indicator, Relationship
from app.models.document_indicator import DocumentIndicator
from app.services.graph.relationship_service import discover_shared_indicators


router = APIRouter(prefix="/graph", tags=["Graph"])

DEFAULT_NODE_LIMIT = 150
DEFAULT_DOCUMENT_INDICATOR_LIMIT = 300


@router.post("/discover")
def discover_graph_relationships():
    try:
        stats = discover_shared_indicators()
        return {
            "status": "completed",
            "stats": stats,
        }
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Graph relationship discovery failed: {str(exc)}",
        ) from exc


@router.get("/documents/{document_id}")
def get_uploaded_document_graph(
    document_id: int,
    limit: int = Query(
        DEFAULT_DOCUMENT_INDICATOR_LIMIT,
        ge=1,
        le=1000,
        description="Maximum number of indicators returned for this document.",
    ),
):
    """
    Return an isolated graph for one uploaded document.

    Document-specific relationships are read from extraction metadata.
    They are not written to the global Relationship table.
    """

    try:
        with Session(engine) as session:
            document = session.get(Document, document_id)

            if document is None or document.source_name != "user_upload":
                raise HTTPException(
                    status_code=404,
                    detail="Uploaded document not found.",
                )

            total_indicators = (
                session.scalar(
                    select(func.count(DocumentIndicator.id)).where(
                        DocumentIndicator.document_id == document_id
                    )
                )
                or 0
            )

            indicator_rows = session.execute(
                select(
                    Indicator.id,
                    Indicator.indicator_type,
                    Indicator.normalized_value,
                )
                .join(
                    DocumentIndicator,
                    DocumentIndicator.indicator_id == Indicator.id,
                )
                .where(
                    DocumentIndicator.document_id == document_id
                )
                .order_by(
                    Indicator.indicator_type,
                    Indicator.normalized_value,
                )
                .limit(limit)
            ).mappings().all()

            extraction_metadata = (
                (document.raw_metadata or {}).get(
                    "indicator_extraction", {}
                )
            )

            evidence_by_indicator = {}

            for item in extraction_metadata.get("indicators", []):
                indicator_id = item.get("indicator_id")

                if indicator_id is not None:
                    evidence_by_indicator[indicator_id] = (
                        item.get("evidence", [])
                    )

            nodes = [
                {
                    "id": f"document-{document.id}",
                    "type": "document",
                    "label": document.title,
                    "source": document.source_name,
                }
            ]

            edges = []

            returned_indicator_ids = set()

            for indicator in indicator_rows:
                indicator_id = indicator["id"]
                returned_indicator_ids.add(indicator_id)

                evidence = evidence_by_indicator.get(
                    indicator_id, []
                )

                nodes.append(
                    {
                        "id": f"indicator-{indicator_id}",
                        "type": "indicator",
                        "label": indicator["normalized_value"],
                        "indicator_type": indicator["indicator_type"],
                    }
                )

                edges.append(
                    {
                        "id": (
                            f"document-indicator-{document.id}-"
                            f"{indicator_id}"
                        ),
                        "source": f"document-{document.id}",
                        "target": f"indicator-{indicator_id}",
                        "relationship_type": "extracted_from_document",
                        "description": (
                            evidence[0]
                            if evidence
                            else (
                                "Indicator associated with this "
                                "uploaded document."
                            )
                        ),
                        "evidence": evidence,
                        "confidence": None,
                    }
                )

            # Read document-scoped relationships from extraction metadata.
            # No global database relationships are created or modified.
            extracted_relationships = extraction_metadata.get(
                "relationships", []
            )

            document_relationship_edges = []

            for relationship in extracted_relationships:
                source_id = relationship.get("source_indicator_id")
                target_id = relationship.get("target_indicator_id")

                # Both endpoints must exist in this returned graph.
                if (
                    source_id not in returned_indicator_ids
                    or target_id not in returned_indicator_ids
                ):
                    continue

                relationship_type = relationship.get(
                    "relationship_type", "explicit_relationship"
                )

                evidence_text = relationship.get("evidence", "")

                document_relationship_edges.append(
                    {
                        "id": (
                            f"document-relationship-{document.id}-"
                            f"{source_id}-{target_id}-"
                            f"{len(document_relationship_edges)}"
                        ),
                        "source": f"indicator-{source_id}",
                        "target": f"indicator-{target_id}",
                        "relationship_type": relationship_type,
                        "description": evidence_text,
                        "evidence": evidence_text,
                        "evidence_kind": relationship.get(
                            "evidence_kind", "explicit_text"
                        ),
                        "confidence": None,
                    }
                )

            edges.extend(document_relationship_edges)

            returned_indicators = len(indicator_rows)
            returned_relationships = len(document_relationship_edges)
            total_extracted_relationships = len(extracted_relationships)

            return {
                "document": {
                    "id": document.id,
                    "title": document.title,
                    "original_filename": document.original_filename,
                    "file_type": document.file_type,
                    "status": document.status,
                },
                "nodes": nodes,
                "edges": edges,
                "stats": {
                    "document_nodes": 1,
                    "indicator_nodes": total_indicators,
                    "document_indicator_relationships": total_indicators,
                    "discovered_relationships": (
                        total_extracted_relationships
                    ),
                    "relationships": (
                        total_indicators + total_extracted_relationships
                    ),
                },
                "meta": {
                    "node_limit": limit + 1,
                    "returned_nodes": len(nodes),
                    "returned_edges": len(edges),
                    "total_indicators": total_indicators,
                    "returned_indicators": returned_indicators,
                    "total_extracted_relationships": (
                        total_extracted_relationships
                    ),
                    "returned_extracted_relationships": (
                        returned_relationships
                    ),
                    "extraction_version": extraction_metadata.get(
                        "version"
                    ),
                    "truncated": returned_indicators < total_indicators,
                },
            }

    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Could not load uploaded document graph: {str(exc)}",
        ) from exc


@router.get("/")
def get_relationship_graph(
    limit: int = Query(
        DEFAULT_NODE_LIMIT,
        ge=20,
        le=300,
        description="Maximum number of graph nodes to return.",
    )
):
    """
    Return a bounded subset of the existing global threat graph.

    Statistics represent the complete database.
    Nodes and edges represent only the selected graph subset.

    This endpoint does not create, delete, or rediscover relationships.
    """

    try:
        with Session(engine) as session:

            total_documents = (
                session.scalar(
                    select(func.count()).select_from(Document)
                )
                or 0
            )

            total_indicators = (
                session.scalar(
                    select(func.count()).select_from(Indicator)
                )
                or 0
            )

            total_document_indicator_links = (
                session.scalar(
                    select(func.count()).select_from(DocumentIndicator)
                )
                or 0
            )

            total_discovered_relationships = (
                session.scalar(
                    select(func.count()).select_from(Relationship)
                )
                or 0
            )

            document_budget = min(limit // 2, total_documents)

            document_rows = session.execute(
                select(
                    Document.id,
                    Document.title,
                    Document.source_name,
                    func.count(
                        DocumentIndicator.indicator_id
                    ).label("indicator_count"),
                )
                .outerjoin(
                    DocumentIndicator,
                    DocumentIndicator.document_id == Document.id,
                )
                .group_by(
                    Document.id,
                    Document.title,
                    Document.source_name,
                )
                .order_by(
                    desc("indicator_count"),
                    desc(Document.id),
                )
                .limit(document_budget)
            ).mappings().all()

            document_ids = [row["id"] for row in document_rows]

            indicator_budget = limit - len(document_rows)
            indicator_rows = []

            if indicator_budget > 0 and document_ids:
                indicator_rows = session.execute(
                    select(
                        Indicator.id,
                        Indicator.indicator_type,
                        Indicator.normalized_value,
                        func.count(
                            DocumentIndicator.document_id
                        ).label("document_count"),
                    )
                    .join(
                        DocumentIndicator,
                        DocumentIndicator.indicator_id == Indicator.id,
                    )
                    .where(
                        DocumentIndicator.document_id.in_(document_ids)
                    )
                    .group_by(
                        Indicator.id,
                        Indicator.indicator_type,
                        Indicator.normalized_value,
                    )
                    .order_by(
                        desc("document_count"),
                        Indicator.id,
                    )
                    .limit(indicator_budget)
                ).mappings().all()

            remaining_indicator_budget = (
                indicator_budget - len(indicator_rows)
            )

            if remaining_indicator_budget > 0:
                indicator_query = select(
                    Indicator.id,
                    Indicator.indicator_type,
                    Indicator.normalized_value,
                )

                selected_indicator_ids = [
                    row["id"] for row in indicator_rows
                ]

                if selected_indicator_ids:
                    indicator_query = indicator_query.where(
                        ~Indicator.id.in_(selected_indicator_ids)
                    )

                extra_indicators = session.execute(
                    indicator_query
                    .order_by(Indicator.id.desc())
                    .limit(remaining_indicator_budget)
                ).mappings().all()

                indicator_rows = (
                    list(indicator_rows) + list(extra_indicators)
                )

            indicator_ids = [row["id"] for row in indicator_rows]

            nodes = [
                {
                    "id": f"document-{doc['id']}",
                    "type": "document",
                    "label": doc["title"],
                    "source": doc["source_name"],
                }
                for doc in document_rows
            ]

            nodes.extend(
                [
                    {
                        "id": f"indicator-{indicator['id']}",
                        "type": "indicator",
                        "label": indicator["normalized_value"],
                        "indicator_type": indicator["indicator_type"],
                    }
                    for indicator in indicator_rows
                ]
            )

            document_indicator_links = []

            if document_ids and indicator_ids:
                document_indicator_links = session.execute(
                    select(
                        DocumentIndicator.document_id,
                        DocumentIndicator.indicator_id,
                    ).where(
                        DocumentIndicator.document_id.in_(document_ids),
                        DocumentIndicator.indicator_id.in_(indicator_ids),
                    )
                ).mappings().all()

            edges = []

            for link in document_indicator_links:
                edges.append(
                    {
                        "id": (
                            f"document-indicator-{link['document_id']}-"
                            f"{link['indicator_id']}"
                        ),
                        "source": f"document-{link['document_id']}",
                        "target": f"indicator-{link['indicator_id']}",
                        "relationship_type": "contains_indicator",
                        "description": (
                            "This indicator was extracted from or associated "
                            "with this source document."
                        ),
                        "confidence": None,
                    }
                )

            relationships = []

            if document_ids or indicator_ids:
                conditions = []

                if document_ids:
                    conditions.append(
                        and_(
                            Relationship.source_document_id.in_(document_ids),
                            Relationship.target_document_id.in_(document_ids),
                        )
                    )

                if indicator_ids:
                    conditions.append(
                        and_(
                            Relationship.source_indicator_id.in_(indicator_ids),
                            Relationship.target_indicator_id.in_(indicator_ids),
                        )
                    )

                if document_ids and indicator_ids:
                    conditions.extend(
                        [
                            and_(
                                Relationship.source_document_id.in_(document_ids),
                                Relationship.target_indicator_id.in_(indicator_ids),
                            ),
                            and_(
                                Relationship.source_indicator_id.in_(indicator_ids),
                                Relationship.target_document_id.in_(document_ids),
                            ),
                        ]
                    )

                relationships = session.execute(
                    select(
                        Relationship.id,
                        Relationship.source_document_id,
                        Relationship.target_document_id,
                        Relationship.source_indicator_id,
                        Relationship.target_indicator_id,
                        Relationship.relationship_type,
                        Relationship.description,
                        Relationship.confidence,
                    )
                    .where(or_(*conditions))
                    .order_by(Relationship.id)
                ).mappings().all()

            for rel in relationships:
                source_id = (
                    f"document-{rel['source_document_id']}"
                    if rel["source_document_id"] is not None
                    else (
                        f"indicator-{rel['source_indicator_id']}"
                        if rel["source_indicator_id"] is not None
                        else None
                    )
                )

                target_id = (
                    f"document-{rel['target_document_id']}"
                    if rel["target_document_id"] is not None
                    else (
                        f"indicator-{rel['target_indicator_id']}"
                        if rel["target_indicator_id"] is not None
                        else None
                    )
                )

                if source_id is None or target_id is None:
                    continue

                edges.append(
                    {
                        "id": f"relationship-{rel['id']}",
                        "source": source_id,
                        "target": target_id,
                        "relationship_type": rel["relationship_type"],
                        "description": rel["description"] or "",
                        "confidence": rel["confidence"],
                    }
                )

            return {
                "nodes": nodes,
                "edges": edges,
                "stats": {
                    "document_nodes": total_documents,
                    "indicator_nodes": total_indicators,
                    "document_indicator_relationships": (
                        total_document_indicator_links
                    ),
                    "discovered_relationships": (
                        total_discovered_relationships
                    ),
                    "relationships": (
                        total_document_indicator_links
                        + total_discovered_relationships
                    ),
                },
                "meta": {
                    "node_limit": limit,
                    "returned_nodes": len(nodes),
                    "returned_edges": len(edges),
                    "truncated": (
                        len(nodes) < total_documents + total_indicators
                    ),
                },
            }

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Could not load threat graph: {str(exc)}",
        ) from exc
