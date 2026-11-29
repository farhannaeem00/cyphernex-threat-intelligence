import json

import mlflow

import re

from collections import Counter

from typing import TypedDict

from app.services.investigation.deterministic_report import (

    build_deterministic_report,

)

from langgraph.graph import END, START, StateGraph

from sqlalchemy import select

from sqlalchemy.orm import Session

from app.db.session import engine

from app.models import Investigation, InvestigationSource

from app.models.document import Document

from app.services.ai.llm_provider import GroqLLMProvider

from app.services.rag.retrieval_service import retrieve_evidence

from app.services.investigation.graph_context_service import (

    build_graph_context,

)

class InvestigationState(TypedDict, total=False):

    query: str

    limit: int

    document_ids: list[int] | None

    evidence: list[dict]

    report: str

    error: str

# Claims that require particular caution. These are warning heuristics,

# not a substitute for a human analyst reviewing the cited passages.

CAUTION_TERMS = {

    "phishing": (

        "this is phishing",

        "confirmed phishing",

        "phishing activity was observed",

    ),

    "campaign attribution": (

        "belongs to the same campaign",

        "part of the same campaign",

        "same threat campaign",

        "attributed to the same campaign",

    ),

    "common ownership": (

        "same owner",

        "common owner",

        "owned by the same actor",

        "same operator",

    ),

    "command-and-control attribution": (

        "confirmed c2 infrastructure",

        "same command-and-control infrastructure",

        "shared c2 infrastructure",

    ),

    "malware execution": (

        "malware was executed",

        "successfully executed the malware",

        "malware execution was confirmed",

    ),

    "dropper behavior": (

        "confirmed dropper",

        "this url is a dropper",

        "the url delivers a dropper",

    ),

    "confirmed compromise": (

        "host was compromised",

        "system was compromised",

        "confirmed compromise occurred",

        "successful compromise",

    ),

    "unsupported tag interpretation": (

        "macos-specific activity",

        "macos-specific tags",

        "macos-specific payload",

        "linux-based malware",

        "linux malware",

        "consistent with linux-based malware",

        "commonly associated with known botnet families",

        "possible compatibility with arm devices",

        "potential compatibility with arm devices",

        "the host may be a honeypot",

        "host is a honeypot",

        "honeypot activity",

    ),

    "unsupported malware-family attribution": (

        "associated with mirai activity",

        "associated with mozi activity",

        "mirai-type activity",

        "mozi botnet family",

        "mirai botnet family",

    ),

}

@mlflow.trace(name="retrieve_evidence", span_type="RETRIEVER")

def _retrieve_node(state: InvestigationState) -> InvestigationState:

    evidence = retrieve_evidence(

        state["query"],

        limit=state.get("limit", 6),

        document_ids=state.get("document_ids"),

    )

    return {"evidence": evidence}

@mlflow.trace(name="groq_investigation_analysis", span_type="LLM")
def _analyze_node(state: InvestigationState) -> InvestigationState:
    """Treat Groq as optional; provider errors must not abort report creation."""
    try:
        provider = GroqLLMProvider()
        analysis = provider.generate_investigation(
            query=state["query"],
            evidence=state.get("evidence", []),
        )
        return {"report": analysis}
    except Exception as exc:
        return {
            "report": "",
            "error": f"Optional Groq analysis unavailable: {type(exc).__name__}: {exc}",
        }

def build_investigation_graph():

    workflow = StateGraph(InvestigationState)

    workflow.add_node("retrieve_evidence", _retrieve_node)

    workflow.add_node("analyze_evidence", _analyze_node)

    workflow.add_edge(START, "retrieve_evidence")

    workflow.add_edge("retrieve_evidence", "analyze_evidence")

    workflow.add_edge("analyze_evidence", END)

    return workflow.compile()

def _parse_source_payload(text: str) -> dict | None:

    """Parse a JSON payload directly or from a JSON object inside a chunk."""

    if not isinstance(text, str) or not text.strip():

        return None

    try:

        payload = json.loads(text)

        if isinstance(payload, dict):

            return payload

    except json.JSONDecodeError:

        pass

    start = text.find("{")

    end = text.rfind("}")

    if start < 0 or end <= start:

        return None

    try:

        payload = json.loads(text[start : end + 1])

        return payload if isinstance(payload, dict) else None

    except json.JSONDecodeError:

        return None

def _source_statistics(evidence: list[dict]) -> list[str]:

    """Calculate auditable statistics from unique, parseable source records."""

    records: dict[str, dict] = {}

    for index, item in enumerate(evidence, start=1):

        payload = _parse_source_payload(item.get("chunk_text", ""))

        if not isinstance(payload, dict):

            continue

        source_id = item.get("source_id") or f"S{index}"

        external_id = payload.get("id")

        record_key = (

            str(external_id)

            if external_id is not None

            else source_id

        )

        records[record_key] = {

            "source_id": source_id,

            "payload": payload,

        }

    if not records:

        return [

            f"- Retrieved evidence passages: {len(evidence)}.",

            "- Unique parseable source records: 0.",

            "- Statistics could not be calculated because no source records were parseable.",

        ]

    parsed = list(records.values())

    lines = [

        f"- Retrieved evidence passages: {len(evidence)}.",

        f"- Unique parseable source records: {len(parsed)}.",

    ]

    threat_types = Counter()

    url_statuses = Counter()

    reporters = Counter()

    tags = Counter()

    for record in parsed:

        payload = record["payload"]

        threat_type = payload.get("threat")

        if threat_type:

            threat_types[str(threat_type)] += 1

        url_status = payload.get("url_status")

        if url_status:

            url_statuses[str(url_status)] += 1

        reporter = payload.get("reporter")

        if reporter:

            reporters[str(reporter)] += 1

        source_tags = payload.get("tags", [])

        if isinstance(source_tags, list):

            for tag in source_tags:

                if isinstance(tag, (str, int, float)) and str(tag).strip():

                    tags[str(tag).strip().casefold()] += 1

    if threat_types:

        lines.append("- Threat classifications:")

        for name, count in threat_types.most_common():

            lines.append(f"  - `{name}`: {count} records.")

    if url_statuses:

        lines.append("- Recorded URL statuses:")

        for name, count in url_statuses.most_common():

            lines.append(f"  - `{name}`: {count} records.")

    if reporters:

        lines.append("- Reporters:")

        for name, count in reporters.most_common():

            lines.append(f"  - `{name}`: {count} records.")

    if tags:

        lines.append("- Source-reported tags:")

        for name, count in tags.most_common():

            lines.append(f"  - `{name}`: {count} records.")

    return lines

def _build_observed_evidence_table(evidence: list[dict]) -> str:

    """Build the observed evidence table directly from retrieved source records."""

    records: dict[str, dict] = {}

    for index, item in enumerate(evidence, start=1):

        payload = _parse_source_payload(item.get("chunk_text", ""))

        if not isinstance(payload, dict):

            continue

        source_id = item.get("source_id") or f"S{index}"

        external_id = payload.get("id")

        # Deduplicate records using their original source ID.

        record_key = str(external_id) if external_id is not None else source_id

        records[record_key] = {

            "source_id": source_id,

            "payload": payload,

        }

    headers = [

        "Record",

        "Host",

        "URL",

        "Status",

        "Blacklists",

        "Reporter",

        "Tags",

        "Threat",

        "Source",

    ]

    lines = [

        "| " + " | ".join(headers) + " |",

        "| " + " | ".join(["---"] * len(headers)) + " |",

    ]

    def cell(value) -> str:

        """Make values safe for Markdown table cells."""

        if value is None or value == "":

            return "Not provided"

        return str(value).replace("|", r"\|").replace("\n", " ").strip()

    for record in records.values():

        payload = record["payload"]

        source_id = record["source_id"]

        record_id = payload.get("id", "Not provided")

        host = payload.get("host", "Not provided")

        url = payload.get("url")

        status = payload.get("url_status", "Not provided")

        reporter = payload.get("reporter", "Not provided")

        threat = payload.get("threat", "Not provided")

        # Render the URL as a link when it is available.

        if isinstance(url, str) and url.strip():

            url_cell = f"[Open URL]({url.strip()})"

        else:

            url_cell = "Not provided"

        # Include all blacklist results present in the source record.

        blacklists = payload.get("blacklists", {})

        if isinstance(blacklists, dict) and blacklists:

            blacklist_cell = "; ".join(

                f"{name}={value}"

                for name, value in sorted(blacklists.items())

            )

        else:

            blacklist_cell = "Not provided"

        tags = payload.get("tags", [])

        if isinstance(tags, list) and tags:

            tags_cell = ", ".join(str(tag) for tag in tags)

        else:

            tags_cell = "Not provided"

        row = [

            cell(record_id),

            cell(host),

            url_cell,

            cell(status),

            cell(blacklist_cell),

            cell(reporter),

            cell(tags_cell),

            cell(threat),

            cell(f"[{source_id}]"),

        ]

        lines.append("| " + " | ".join(row) + " |")

    if not records:

        return (

            "No parseable source records were available "

            "to generate the observed evidence table."

        )

    return "\n".join(lines)

def _replace_observed_evidence_section(

    report: str,

    evidence: list[dict],

) -> str:

    """Replace the LLM-generated evidence section with the deterministic table."""

    table = _build_observed_evidence_table(evidence)

    section = "## Observed evidence\n\n" + table

    pattern = re.compile(

        r"(?im)^##\s+Observed evidence\s*$.*?"

        r"(?=^##\s+|\Z)",

        re.DOTALL,

    )

    if pattern.search(report):

        return pattern.sub(lambda _: section + "\n\n", report, count=1)

    # If the LLM omitted the section, insert it after the executive summary.

    executive_pattern = re.compile(

        r"(?im)^##\s+Executive summary\s*$.*?"

        r"(?=^##\s+|\Z)",

        re.DOTALL,

    )

    if executive_pattern.search(report):

        return executive_pattern.sub(

            lambda match: match.group(0).rstrip()

            + "\n\n"

            + section

            + "\n\n",

            report,

            count=1,

        )

    # Fallback if the expected headings are missing.

    return report.rstrip() + "\n\n" + section + "\n"

def _validate_report(

    report: str,

    evidence: list[dict],

) -> tuple[str, list[str]]:

    """

    Run deterministic checks on source references, explicit tag mappings,

    and high-risk claims.

    These checks identify inconsistencies and claims requiring review.

    They do not prove semantic support for every sentence.

    """

    warnings: list[str] = []

    valid_ids = {

        item.get("source_id")

        for item in evidence

        if isinstance(item.get("source_id"), str)

    }

    # 1. Validate citation IDs.

    cited_ids = set(re.findall(r"\[(S\d+)\]", report))

    invalid_ids = sorted(

        cited_ids - valid_ids,

        key=lambda value: int(value[1:]),

    )

    for invalid_id in invalid_ids:

        report = report.replace(

            f"[{invalid_id}]",

            f"[UNVERIFIED SOURCE REFERENCE: {invalid_id}]",

        )

        warnings.append(

            f"Unknown source reference [{invalid_id}]."

        )

    # 2. Build exact source-to-tag mappings from retrieved passages.

    tag_sources: dict[str, set[str]] = {}

    source_tags: dict[str, set[str]] = {}

    source_text: dict[str, str] = {}

    for item in evidence:

        source_id = item.get("source_id")

        if not isinstance(source_id, str):

            continue

        chunk_text = item.get("chunk_text", "")

        source_text[source_id] = (

            chunk_text if isinstance(chunk_text, str) else ""

        )

        payload = _parse_source_payload(source_text[source_id])

        if not isinstance(payload, dict):

            continue

        tags = payload.get("tags", [])

        normalized_tags = {

            str(tag).strip().casefold()

            for tag in tags

            if isinstance(tag, (str, int, float))

            and str(tag).strip()

        } if isinstance(tags, list) else set()

        source_tags[source_id] = normalized_tags

        for tag in normalized_tags:

            tag_sources.setdefault(tag, set()).add(source_id)

    # 3. Validate explicit tag-to-source claims.

    # Example: "mirai appears in [S1], [S2] and [S3]."

    source_pattern = re.compile(
        r"\b([A-Za-z0-9_.-]+)\s+"
        r"(?:appears|occurs|is present)\s+in\s*:?[ \t]*"
        r"((?:\[S\d+\])(?:\s*,?\s*(?:and\s*)?\[S\d+\])*)",
        re.IGNORECASE,
    )

    for match in source_pattern.finditer(report):

        tag = match.group(1).casefold()

        claimed_sources = {

            value.upper()

            for value in re.findall(

                r"S\d+",

                match.group(2),

                re.IGNORECASE,

            )

        }

        actual_sources = tag_sources.get(tag)

        if actual_sources is None:

            warnings.append(

                f"Tag '{tag}' was claimed in "

                f"{sorted(claimed_sources)}, but was not found "

                "in parsed source metadata."

            )

        elif claimed_sources != actual_sources:

            warnings.append(

                f"Tag-source mismatch for '{tag}': "

                f"report lists {sorted(claimed_sources)}, "

                f"actual sources are {sorted(actual_sources)}."

            )

    # 4. Check explicit tag counts when the report uses a recognizable form.

    # Examples: "mirai: 3 records" or "`mirai` appears in 3 records".

    count_patterns = [

        re.compile(

            r"`?([A-Za-z0-9_.-]+)`?\s*:\s*(\d+)\s+records?",

            re.IGNORECASE,

        ),

        re.compile(

            r"`?([A-Za-z0-9_.-]+)`?\s+appears\s+in\s+"

            r"(\d+)\s+records?",

            re.IGNORECASE,

        ),

    ]

    for pattern in count_patterns:

        for match in pattern.finditer(report):

            tag = match.group(1).casefold()

            claimed_count = int(match.group(2))

            actual_count = len(tag_sources.get(tag, set()))

            if tag in tag_sources and claimed_count != actual_count:

                warnings.append(

                    f"Tag-count mismatch for '{tag}': report states "

                    f"{claimed_count}, but parsed metadata shows "

                    f"{actual_count} unique source records."

                )

    # 5. Flag high-risk claims, while avoiding common explicit negations.

    lower_report = report.casefold()

    negation_patterns = (

        r"\bno claim of\b",

        r"\bno evidence to support\b",

        r"\bdoes not support\b",

        r"\bdo not support\b",

        r"\bwithout evidence of\b",

        r"\bnot supported by\b",

        r"\bnot sufficient to establish\b",

        r"\bdoes not prove\b",

        r"\bdo not prove\b",

        r"\bdoes not confirm\b",

        r"\bdo not confirm\b",

        r"\bnot confirmed\b",

        r"\bnot established\b",

        r"\bno evidence (?:of|for)\b",

        r"\bcannot establish\b",

        r"\bcan't establish\b",

        r"\bnot independently verified\b",

        r"\bdoes not establish\b",

        r"\bdoes not demonstrate\b",

        r"\bdoes not imply\b",

        r"\bnot proof of\b",

        r"\bdoes not independently verify\b",

        r"\bdo not independently verify\b",

        r"\bcannot independently verify\b",

        r"\bnot independently confirmed\b",

        r"\bnot evidence of\b",

        r"\bnot evidence that\b",

        r"\bcannot verify\b",

        r"\bcan't verify\b",

        r"\bis not established\b",

        r"\bare not established\b",

        r"\bhas not been established\b",

        r"\bhave not been established\b",

        r"\bwas not confirmed\b",

        r"\bwere not confirmed\b",

        r"\bcannot be confirmed\b",

        r"\bhas not been confirmed\b",

        r"\bhave not been confirmed\b",

    )

    for category, phrases in CAUTION_TERMS.items():

        for phrase in phrases:

            phrase_lower = phrase.casefold()

            for match in re.finditer(

                r"\b" + re.escape(phrase_lower) + r"\b",

                lower_report,

            ):

                # Inspect the sentence containing the flagged claim.

                sentence_start = max(

                    lower_report.rfind(".", 0, match.start()),

                    lower_report.rfind("!", 0, match.start()),

                    lower_report.rfind("?", 0, match.start()),

                    lower_report.rfind("\n", 0, match.start()),

                ) + 1

                sentence_end_candidates = [

                    position

                    for position in (

                        lower_report.find(".", match.end()),

                        lower_report.find("!", match.end()),

                        lower_report.find("?", match.end()),

                        lower_report.find("\n", match.end()),

                    )

                    if position != -1

                ]

                sentence_end = (

                    min(sentence_end_candidates)

                    if sentence_end_candidates

                    else len(lower_report)

                )

                sentence = lower_report[sentence_start:sentence_end]

                # Check both before and after the flagged phrase.

                explicitly_negated = any(

                    re.search(pattern, sentence)

                    for pattern in negation_patterns

                )

                if not explicitly_negated:

                    warnings.append(

                        f"High-risk claim requires analyst review "

                        f"({category}): '{phrase}'."

                    )

                    break

    if not evidence:

        warnings.append("No source evidence was retrieved.")

    warnings = list(dict.fromkeys(warnings))

    return report, warnings

def _append_validation_section(

    report: str,

    evidence: list[dict],

    warnings: list[str],

) -> str:

    lines = [

        "## Automated report validation",

        "",

        "- Citation validation checks whether cited source IDs exist in the "

        "retrieved evidence. It does not prove that each citation semantically "

        "supports the associated claim.",

        "",

    ]

    if warnings:

        lines.append("### Warnings")

        lines.append("")

        for warning in warnings:

            lines.append(f"- {warning}")

    else:

        lines.append("No automated validation warnings were detected.")

    return report.rstrip() + "\n\n" + "\n".join(lines)

def _extract_ai_analysis(report: str) -> str:

    """

    Keep only the Potential relationships and inferences section

    from the LLM response.

    This also supports older LLM responses that contain a full report.

    """

    if not report:

        return "No additional relationships or inferences were generated."

    pattern = (

        r"(?ims)^##\s*Potential relationships and inferences\s*\n+"

        r"(.*?)(?=^##\s+|\Z)"

    )

    match = re.search(pattern, report)

    if match:

        analysis = match.group(1).strip()

    else:

        analysis = report.strip()

    # Remove any repeated section heading.

    analysis = re.sub(

        r"(?im)^##\s*Potential relationships and inferences\s*$",

        "",

        analysis,

    ).strip()

    if not analysis:

        return "No additional relationships or inferences were generated."

    return analysis

def _format_graph_context(graph_context: dict) -> str:

    """Format database graph connections as a report section."""

    connections = graph_context.get("connections", [])

    related_documents = graph_context.get("related_documents", [])

    lines = [

        "## Graph-based connections",

        "",

        (

            "The following connections were retrieved from the existing "

            "threat-intelligence relationship graph. They are recorded "

            "relationships, not independent confirmation of attribution "

            "or compromise."

        ),

        "",

    ]

    if not connections:

        lines.extend(

            [

                "No direct graph relationships were found for the "

                "documents retrieved in this investigation.",

                "",

            ]

        )

    else:

        for connection in connections:

            source = connection["source"]

            target = connection["target"]

            source_label = (

                f"{source['type']} `{source['label']}`"

            )

            target_label = (

                f"{target['type']} `{target['label']}`"

            )

            lines.append(

                f"### {source_label} → {target_label}"

            )

            lines.append("")

            lines.append(

                f"- Relationship type: "

                f"`{connection['relationship_type']}`"

            )

            description = connection.get("description")

            if description:

                lines.append(f"- Recorded explanation: {description}")

            confidence = connection.get("confidence")

            if confidence is not None:

                lines.append(

                    f"- Stored relationship score: `{confidence:.2f}`"

                )

            else:

                lines.append("- Stored relationship score: Not available")

            lines.append("")

    if related_documents:

        lines.extend(

            [

                "### Documents represented in graph context",

                "",

            ]

        )

        for document in related_documents:

            lines.append(

                f"- Document {document['document_id']}: "

                f"{document['title']} "

                f"(source: {document['source_name'] or 'Not provided'})"

            )

        lines.append("")

    lines.extend(

        [

            "### Interpretation limitations",

            "",

            "- Relationship scores are evidence-strength heuristics, "

            "not statistical probabilities.",

            "- Shared tags, reporters, URL paths, or dates do not by "

            "themselves establish common ownership or campaign attribution.",

            "- A graph connection does not independently verify malware "

            "execution, successful compromise, or malicious intent.",

            "- Connected documents should be reviewed at their original "

            "source before drawing operational conclusions.",

        ]

    )

    return "\n".join(lines)

def _hydrate_evidence_from_documents(evidence: list[dict]) -> list[dict]:
    """
    Replace truncated RAG chunks with the complete source document content
    for deterministic parsing and validation. Original evidence remains
    unchanged for citation offsets and persisted investigation passages.
    """
    document_ids = sorted({
        int(item["document_id"])
        for item in evidence
        if item.get("document_id") is not None
    })
    if not document_ids:
        return [dict(item) for item in evidence]
    with Session(engine) as session:
        rows = session.execute(
            select(Document.id, Document.content).where(
                Document.id.in_(document_ids)
            )
        ).all()

    content_by_id = {
        int(document_id): content
        for document_id, content in rows
        if isinstance(content, str) and content.strip()
    }

    hydrated = []
    for item in evidence:
        enriched = dict(item)
        document_id = item.get("document_id")
        if document_id is not None:
            full_content = content_by_id.get(int(document_id))
            if full_content:
                enriched["chunk_text"] = full_content
        hydrated.append(enriched)

    return hydrated


def _scope_graph_context(graph_context: dict, seed_document_ids: list[int]) -> dict:
    """Keep graph edges tied to this investigation's retrieved documents.

    Document-document edges require both documents to be in the evidence set.
    Document-indicator edges are retained only when their document endpoint
    belongs to the evidence set. This preserves useful IOC links without
    importing unrelated reports.
    """
    allowed_ids = {int(value) for value in seed_document_ids}

    def endpoint_type(endpoint):
        return str(endpoint.get("type", "")).casefold() if isinstance(endpoint, dict) else ""

    def is_seed_document(endpoint):
        if endpoint_type(endpoint) != "document":
            return False
        try:
            return int(endpoint.get("id")) in allowed_ids
        except (TypeError, ValueError):
            return False

    scoped = dict(graph_context or {})
    kept = []
    for connection in (graph_context or {}).get("connections", []):
        source = connection.get("source", {})
        target = connection.get("target", {})
        source_is_doc = endpoint_type(source) == "document"
        target_is_doc = endpoint_type(target) == "document"

        if source_is_doc and target_is_doc:
            valid = is_seed_document(source) and is_seed_document(target)
        elif source_is_doc or target_is_doc:
            # A document-to-indicator edge is relevant only when its
            # document endpoint is one of the retrieved evidence documents.
            valid = is_seed_document(source) or is_seed_document(target)
        else:
            valid = False

        if valid:
            kept.append(connection)

    scoped["connections"] = kept
    scoped["related_documents"] = [
        document for document in (graph_context or {}).get("related_documents", [])
        if document.get("document_id") is not None
        and int(document["document_id"]) in allowed_ids
    ]
    scoped["relationship_count"] = len(kept)
    scoped["related_document_count"] = len(scoped["related_documents"])
    return scoped


def _correct_ip_indicator_labels(report: str) -> str:
    """Correct IPv4 literals incorrectly labelled as hostnames in report text."""
    import ipaddress

    pattern = re.compile(r"(?m)^(- \*\*hostname:\*\* `)([^`]+)(`)")
    def replace(match):
        value = match.group(2).strip()
        try:
            ipaddress.ip_address(value)
            return match.group(1).replace("hostname", "ip") + value + match.group(3)
        except ValueError:
            return match.group(0)
    return pattern.sub(replace, report)


def _deterministic_metadata_inferences(evidence: list[dict]) -> str:
    """Create safe, exact metadata overlaps from complete retrieved payloads."""
    tag_map = {}
    reporter_map = {}
    path_map = {}

    for item in evidence:
        raw = item.get("chunk_text", "")
        try:
            payload = json.loads(raw) if isinstance(raw, str) else {}
        except (TypeError, json.JSONDecodeError):
            payload = {}
        if not isinstance(payload, dict):
            continue
        sid = item.get("source_id", "source")
        for tag in payload.get("tags", []) if isinstance(payload.get("tags"), list) else []:
            if isinstance(tag, str) and tag.strip():
                tag_map.setdefault(tag.strip().casefold(), []).append(sid)
        reporter = payload.get("reporter")
        if isinstance(reporter, str) and reporter.strip():
            reporter_map.setdefault(reporter.strip().casefold(), []).append(sid)
        url = payload.get("url")
        if isinstance(url, str):
            from urllib.parse import urlsplit
            try:
                path = urlsplit(url).path
            except ValueError:
                path = ""
            if path:
                path_map.setdefault(path, []).append(sid)

    lines = []
    for heading, mapping, label in (
        ("Exact repeated source tags", tag_map, "tag"),
        ("Exact repeated reporter values", reporter_map, "reporter"),
        ("Matching URL paths", path_map, "path"),
    ):
        overlaps = [(value, sorted(set(ids))) for value, ids in mapping.items() if len(set(ids)) > 1]
        if overlaps:
            lines.append(f"### {heading}")
            for value, ids in sorted(overlaps):
                refs = ", ".join(f"[{sid}]" for sid in ids)
                lines.append(f"- `{value}` is recorded in {refs}.")
    if not lines:
        return (
            "No exact repeated tags, reporter values, or URL paths were found "
            "in the complete retrieved source payloads."
        )
    lines.append(
        "These are source-metadata overlaps only. They do not establish "
        "identical payloads, common infrastructure, coordination, compromise, "
        "or campaign attribution."
    )
    return "\n".join(lines)


def _usable_ai_analysis(text: str) -> bool:
    if not isinstance(text, str) or not text.strip():
        return False
    # Groq output with mojibake/garbled headings was observed in investigation
    # reports. Do not publish it as analyst-facing intelligence.
    if "â" in text or "�" in text or "\\ufffd" in text:
        return False
    return len(text.strip()) >= 20


@mlflow.trace(name="run_investigation", span_type="CHAIN")

def run_investigation(

    query: str,

    *,

    limit: int = 6,

    document_ids: list[int] | None = None,

) -> dict:

    graph = build_investigation_graph()

    result = graph.invoke({

        "query": query,

        "limit": limit,

        "document_ids": document_ids,

    })

    evidence = result.get("evidence", [])

    ai_analysis = _extract_ai_analysis(result.get("report", ""))

    # Build graph context using the documents retrieved by RAG.

    seed_document_ids = sorted(

        {

            int(item["document_id"])

            for item in evidence

            if item.get("document_id") is not None

        }

    )

    with Session(engine) as session:

        graph_context = build_graph_context(

            session=session,

            document_ids=seed_document_ids,

        )

    graph_context = _scope_graph_context(graph_context, seed_document_ids)
    graph_context_report = _format_graph_context(graph_context)

    # RAG chunks are intentionally short and can cut JSON source records.
    # Use the full stored document content for deterministic report fields
    # and validation, while retaining the original passages for citations.
    report_evidence = _hydrate_evidence_from_documents(evidence)

    deterministic = build_deterministic_report(report_evidence)
    # Do not publish free-form LLM relationship claims. Citation-ID validation
    # cannot verify that a tag/reporter/path is actually present in each cited
    # record. Generate this section only from exact parsed source metadata.
    ai_analysis = _deterministic_metadata_inferences(report_evidence)

    if isinstance(deterministic, str):
        # The source-aware report builder returns its sections as one Markdown string.
        # Keep that report intact, then append the LLM analysis and stored graph context.
        report = "\n\n".join(
            part.strip()
            for part in (
                deterministic,
                "## Potential relationships and inferences\n\n" + ai_analysis,
                graph_context_report,
            )
            if isinstance(part, str) and part.strip()
        )
    elif isinstance(deterministic, dict):
        # Backward compatibility with the original structured report format.
        required_sections = (
            "executive_summary",
            "observed_evidence",
            "risk_indicators",
            "evidence_gaps",
            "statistics",
        )
        missing_sections = [
            key for key in required_sections if key not in deterministic
        ]
        if missing_sections:
            raise ValueError(
                "Deterministic report is missing sections: "
                + ", ".join(missing_sections)
            )

        report = "\n\n".join([
            "## Executive summary",
            str(deterministic["executive_summary"]),
            "## Observed evidence",
            str(deterministic["observed_evidence"]),
            "## Potential relationships and inferences",
            ai_analysis,
            graph_context_report,
            "## Risk indicators",
            str(deterministic["risk_indicators"]),
            "## Evidence gaps and limitations",
            str(deterministic["evidence_gaps"]),
            "## Source-derived statistics",
            str(deterministic["statistics"]),
        ])
    else:
        raise TypeError(
            "build_deterministic_report() must return a Markdown string "
            "or a dictionary of report sections; got "
            f"{type(deterministic).__name__}."
        )

    report = _correct_ip_indicator_labels(report)
    # Keep report output ASCII-safe across Windows terminals, JSON clients,
    # and databases with inconsistent connection encodings.
    report = (
        report.replace("â€”", " - ")
              .replace("â€“", " - ")
              .replace("â€", "'")
              .replace("Â", "")
              .replace("¯", " ")
              .replace("â", " - ")
              .replace("�", "?")
    )
    report, validation_warnings = _validate_report(report, report_evidence)
    report = report.replace("\u00e2\u0080\u0094", " - ")
    report = report.replace("\u00e2\u0080\u0093", " - ")

    report = _append_validation_section(
        report,
        report_evidence,
        validation_warnings,
    )

    # Persist the report and t  he exact passages used by this investigation.

    with Session(engine) as session:

        investigation = Investigation(

            query=query,

            report=report,

            status="completed",

            evidence_count=len(evidence),

            unverified_source_references=sorted(

                set(re.findall(

                    r"\[UNVERIFIED SOURCE REFERENCE: (S\d+)\]",

                    report,

                )),

                key=lambda value: int(value[1:]),

            ),

        )

        session.add(investigation)

        session.flush()

        for item in evidence:

            session.add(InvestigationSource(

                investigation_id=investigation.id,

                source_label=item["source_id"],

                document_id=item["document_id"],

                chunk_id=item["chunk_id"],

                quoted_text=item["chunk_text"],

                start_offset=item["start_offset"],

                end_offset=item["end_offset"],

                retrieval_score=item["score"],

            ))

        session.commit()

        investigation_id = investigation.id

        created_at = (

            investigation.created_at.isoformat()

            if investigation.created_at

            else None

        )

    return {

        "investigation_id": investigation_id,

        "created_at": created_at,

        "query": query,

        "report": report,

        "unverified_source_references": sorted(

            set(re.findall(

                r"\[UNVERIFIED SOURCE REFERENCE: (S\d+)\]",

                report,

            )),

            key=lambda value: int(value[1:]),

        ),

        "validation_warnings": validation_warnings,

        "evidence_count": len(evidence),

        "graph_context": graph_context,

        "sources": [

            {

                "source_id": item["source_id"],

                "document_id": item["document_id"],

                "chunk_id": item["chunk_id"],

                "title": item["document_title"],

                "source_name": item["source_name"],

                "source_url": item["source_url"],

                "external_id": item["external_id"],

                "start_offset": item["start_offset"],

                "end_offset": item["end_offset"],

                "quoted_text": item["chunk_text"],

                "retrieval_score": item["score"],

            }

            for item in evidence

        ],

        "disclaimer": (

            "AI-generated analysis is investigative assistance, not a "

            "definitive attribution or confirmation of compromise. Automated "

            "validation cannot replace analyst review."

        ),

    }
