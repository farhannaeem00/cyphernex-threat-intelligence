
import ipaddress
import re
from datetime import datetime, timezone
from urllib.parse import urlsplit, urlunsplit

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from app.db.session import engine
from app.models import Document, Indicator
from app.models.document_indicator import DocumentIndicator


# Defanged separators are supported without changing the original evidence text.
DOT = r"(?:\.|\[\.\]|\(\.\))"

URL_PATTERN = re.compile(
    r"""(?i)\b(?:https?|hxxps?|ftp)://[^\s<>"'`]+"""
)

HASH_PATTERNS = (
    ("sha256", re.compile(r"(?i)(?<![a-f0-9])[a-f0-9]{64}(?![a-f0-9])")),
    ("sha1", re.compile(r"(?i)(?<![a-f0-9])[a-f0-9]{40}(?![a-f0-9])")),
    ("md5", re.compile(r"(?i)(?<![a-f0-9])[a-f0-9]{32}(?![a-f0-9])")),
)

IP_PATTERN = re.compile(
    rf"(?<![\d.])(?:\d{{1,3}}{DOT}){{3}}\d{{1,3}}(?![\d.])"
)

HOSTNAME_PATTERN = re.compile(
    rf"(?i)(?<![a-z0-9_-])"
    rf"[a-z0-9](?:[a-z0-9-]{{0,61}}[a-z0-9])?"
    rf"(?:{DOT}[a-z0-9](?:[a-z0-9-]{{0,61}}[a-z0-9])?)+"
    rf"(?![a-z0-9_-])"
)

MAX_EVIDENCE_PER_INDICATOR = 5
EVIDENCE_CONTEXT_CHARS = 120

NON_DOMAIN_SUFFIXES = {
    "pdf", "doc", "docx", "txt", "exe", "dll", "zip", "rar",
    "7z", "js", "py", "json", "csv", "xml", "html", "css",
    "png", "jpg", "jpeg", "gif", "svg", "mp4", "mp3",
    "log", "bin", "dat", "sys", "iso", "sql", "aspx",
}

# Only explicit textual relationship expressions are accepted.
RELATION_PATTERNS = (
    ("connected_to", re.compile(
        r"\b(?:connected[_\s]+to|connects?[_\s]+to)\b", re.I
    )),
    ("connected_from", re.compile(
        r"\bconnected[_\s]+from\b", re.I
    )),
    ("communicates_with", re.compile(
        r"\bcommunicat(?:es|ed|ing)\s+with\b", re.I
    )),
    ("contacts", re.compile(
        r"\b(?:contacts?|contacted)\b", re.I
    )),
    ("resolves_to", re.compile(
        r"\bresolves?\s+to\b", re.I
    )),
    ("downloads_from", re.compile(
        r"\bdownloads?\s+from\b", re.I
    )),
    ("beacons_to", re.compile(
        r"\bbeacons?\s+to\b", re.I
    )),
    ("requested", re.compile(
        r"\brequested\b", re.I
    )),
)

MAX_RELATIONSHIPS = 500
MAX_RELATION_EVIDENCE_CHARS = 600


def _defang_to_canonical(value: str) -> str:
    return (
        value.replace("[.]", ".")
        .replace("(.)", ".")
    )


def _normalise_url(value: str) -> str:
    value = value.replace("hxxps://", "https://")
    value = value.replace("hxxp://", "http://")
    value = _defang_to_canonical(value)

    try:
        parsed = urlsplit(value)
        return urlunsplit(
            (
                parsed.scheme.lower(),
                parsed.netloc.lower(),
                parsed.path,
                parsed.query,
                parsed.fragment,
            )
        )
    except Exception:
        return value.lower()


def _normalise_indicator(indicator_type: str, value: str) -> str:
    value = value.strip()
    value = _defang_to_canonical(value)

    if indicator_type == "url":
        return _normalise_url(value)

    if indicator_type in {"ip", "hostname", "md5", "sha1", "sha256"}:
        return value.lower()

    return value


def _evidence(text: str, start: int, end: int) -> str:
    left = max(0, start - EVIDENCE_CONTEXT_CHARS)
    right = min(len(text), end + EVIDENCE_CONTEXT_CHARS)

    snippet = text[left:right].strip()
    return re.sub(r"\s+", " ", snippet)[:300]


def _valid_hostname(value: str) -> bool:
    value = value.rstrip(".").lower()

    if not value or len(value) > 253:
        return False

    labels = value.split(".")

    if len(labels) < 2:
        return False

    # A public hostname suffix must not be numeric or one character.
    if (
        len(labels[-1]) < 2
        or not labels[-1].isalpha()
        or labels[-1] in NON_DOMAIN_SUFFIXES
    ):
        return False

    for label in labels:
        if (
            not label
            or len(label) > 63
            or label.startswith("-")
            or label.endswith("-")
            or not re.fullmatch(r"[a-z0-9-]+", label)
        ):
            return False

    try:
        ipaddress.ip_address(value)
        return False
    except ValueError:
        pass

    return True


def _indicator_variants(value: str) -> list[str]:
    """Return canonical and common defanged forms for text matching."""
    variants = {
        value,
        value.replace(".", "[.]"),
        value.replace(".", "(.)"),
    }
    return sorted(variants, key=len, reverse=True)


def _find_mentions(sentence: str, indicators: list[dict]) -> list[dict]:
    mentions = []

    for item in indicators:
        value = item["normalized_value"]

        for variant in _indicator_variants(value):
            pattern = re.compile(
                rf"(?<![a-zA-Z0-9]){re.escape(variant)}(?![a-zA-Z0-9])",
                re.I,
            )

            for match in pattern.finditer(sentence):
                mentions.append(
                    {
                        "start": match.start(),
                        "end": match.end(),
                        "indicator": item,
                    }
                )

    # De-duplicate identical mentions and prefer the longest match.
    unique = {}
    for mention in mentions:
        key = (
            mention["start"],
            mention["end"],
            mention["indicator"]["indicator_type"],
            mention["indicator"]["normalized_value"],
        )
        unique[key] = mention

    return sorted(
        unique.values(),
        key=lambda item: (item["start"], -(item["end"] - item["start"])),
    )



def extract_explicit_relationships(
    text: str,
    indicators: list[dict],
) -> list[dict]:
    """
    Extract explicit relationships between indicators.

    Connected_From is normalized into the equivalent
    Connected_To direction, avoiding reciprocal duplicates.
    """
    relationships = []
    seen = set()

    sentences = re.split(r"(?<=[.!?])\s+|\n+", text)

    for sentence in sentences:
        if not sentence.strip():
            continue

        mentions = _find_mentions(sentence, indicators)

        if len(mentions) < 2:
            continue

        for left_index, left in enumerate(mentions):
            for right in mentions[left_index + 1:]:
                left_item = left["indicator"]
                right_item = right["indicator"]

                if (
                    left_item["indicator_type"]
                    == right_item["indicator_type"]
                    and left_item["normalized_value"]
                    == right_item["normalized_value"]
                ):
                    continue

                between = sentence[left["end"]:right["start"]]

                relationship_type = None

                for name, pattern in RELATION_PATTERNS:
                    if pattern.search(between):
                        relationship_type = name
                        break

                if relationship_type is None:
                    continue

                source = left_item
                target = right_item

                # "A Connected_From B" means B Connected_To A.
                if relationship_type == "connected_from":
                    source, target = target, source
                    relationship_type = "connected_to"

                key = (
                    source["indicator_type"],
                    source["normalized_value"],
                    target["indicator_type"],
                    target["normalized_value"],
                    relationship_type,
                )

                if key in seen:
                    continue

                seen.add(key)

                relationships.append(
                    {
                        "source_type": source["indicator_type"],
                        "source_value": source["normalized_value"],
                        "target_type": target["indicator_type"],
                        "target_value": target["normalized_value"],
                        "relationship_type": relationship_type,
                        "evidence": re.sub(
                            r"\s+", " ", sentence.strip()
                        )[:MAX_RELATION_EVIDENCE_CHARS],
                        "evidence_kind": "explicit_text",
                    }
                )

                if len(relationships) >= MAX_RELATIONSHIPS:
                    return relationships

    return relationships

def _is_whois_range_address(
    text: str,
    start: int,
    end: int,
) -> bool:
    candidate = text[start:end].strip()
    candidate = (
        candidate
        .replace("[.]", ".")
        .replace("(.)", ".")
    )

    escaped_ip = re.escape(candidate)

    # Exclude only explicit NetRange endpoints.
    netrange_pattern = (
        rf"\bNetRange\s*:\s*"
        rf"(?:{escaped_ip}\s*-\s*\d{{1,3}}(?:\.\d{{1,3}}){{3}}"
        rf"|\d{{1,3}}(?:\.\d{{1,3}}){{3}}\s*-\s*{escaped_ip})"
    )

    if re.search(netrange_pattern, text, re.IGNORECASE):
        return True

    # Exclude only an IP explicitly used as a CIDR network address.
    cidr_pattern = (
        rf"\b(?:inetnum|inetnum-up|inetrev|CIDR)\s*:\s*"
        rf"{escaped_ip}/\d{{1,2}}\b"
    )

    return bool(re.search(cidr_pattern, text, re.IGNORECASE))

def extract_indicators(text: str) -> list[dict]:
    """
    Extract IP addresses, hostnames, URLs and file hashes.

    Evidence snippets retain the original report text, including
    defanged notation.
    """
    found: dict[tuple[str, str], dict] = {}

    def add(
        indicator_type: str,
        value: str,
        start: int,
        end: int,
    ):
        value = value.strip().rstrip(".,;:!?")

        if not value:
            return

        normalized = _normalise_indicator(indicator_type, value)

        if not normalized:
            return

        if indicator_type == "ip":
            try:
                normalized = str(ipaddress.IPv4Address(normalized))
            except ipaddress.AddressValueError:
                return

        if indicator_type == "hostname" and not _valid_hostname(normalized):
            return

        key = (indicator_type, normalized)

        if key not in found:
            found[key] = {
                "indicator_type": indicator_type,
                "value": value,
                "normalized_value": normalized,
                "evidence": [],
            }

        snippet = _evidence(text, start, end)

        if (
            snippet
            and snippet not in found[key]["evidence"]
            and len(found[key]["evidence"]) < MAX_EVIDENCE_PER_INDICATOR
        ):
            found[key]["evidence"].append(snippet)

    # URLs
    for match in URL_PATTERN.finditer(text):
        value = match.group(0).rstrip(".,;:!?)]}")
        add("url", value, match.start(), match.start() + len(value))

    # File hashes
    for indicator_type, pattern in HASH_PATTERNS:
        for match in pattern.finditer(text):
            add(
                indicator_type,
                match.group(0),
                match.start(),
                match.end(),
            )

        # IPv4 addresses, including defanged forms.
    for match in IP_PATTERN.finditer(text):
        value = match.group(0)
        canonical = _defang_to_canonical(value)

        try:
            ipaddress.IPv4Address(canonical)
        except ipaddress.AddressValueError:
            continue

        # Do not extract WHOIS network-range metadata as threat IPs.
        if _is_whois_range_address(
            text,
            match.start(),
            match.end(),
        ):
            continue

        # Add every valid IP that is not a WHOIS network address.
        add("ip", value, match.start(), match.end())
    

    # Hostnames and domains, including defanged forms.
    for match in HOSTNAME_PATTERN.finditer(text):
        value = match.group(0).rstrip(".")
        canonical = _defang_to_canonical(value).lower()

        if not _valid_hostname(canonical):
            continue

        add("hostname", value, match.start(), match.end())

    return sorted(
        found.values(),
        key=lambda item: (
            item["indicator_type"],
            item["normalized_value"],
        ),
    )


def extract_document_indicators(document_id: int) -> dict:
    """
    Extract indicators for one uploaded document.

    Indicator records may be shared globally through the existing
    uniqueness constraint, but document links and evidence metadata
    remain associated with this specific document.
    """
    with Session(engine) as session:
        document = session.get(Document, document_id)

        if not document or document.source_name != "user_upload":
            raise ValueError("Uploaded document not found.")

        content = document.content or ""
        extracted = extract_indicators(content)

        saved_indicators = []

        for item in extracted:
            session.execute(
                insert(Indicator)
                .values(
                    indicator_type=item["indicator_type"],
                    value=item["value"],
                    normalized_value=item["normalized_value"],
                )
                .on_conflict_do_nothing(
                    index_elements=[
                        "indicator_type",
                        "normalized_value",
                    ]
                )
            )

            indicator = session.scalar(
                select(Indicator).where(
                    Indicator.indicator_type == item["indicator_type"],
                    Indicator.normalized_value == item["normalized_value"],
                )
            )

            if indicator is None:
                raise RuntimeError(
                    "Could not retrieve an extracted indicator after inserting it."
                )

            session.execute(
                insert(DocumentIndicator)
                .values(
                    document_id=document_id,
                    indicator_id=indicator.id,
                )
                .on_conflict_do_nothing(
                    index_elements=["document_id", "indicator_id"]
                )
            )

            saved_indicators.append(
                {
                    "indicator_id": indicator.id,
                    "indicator_type": item["indicator_type"],
                    "value": item["value"],
                    "normalized_value": item["normalized_value"],
                    "evidence": item["evidence"],
                }
            )

        explicit_relationships = extract_explicit_relationships(
            content,
            extracted,
        )

        # Resolve relationship endpoints to database indicator IDs.
        indicator_id_by_key = {
            (
                item["indicator_type"],
                item["normalized_value"],
            ): item["indicator_id"]
            for item in saved_indicators
        }

        saved_relationships = []

        for relationship in explicit_relationships:
            source_id = indicator_id_by_key.get(
                (
                    relationship["source_type"],
                    relationship["source_value"],
                )
            )
            target_id = indicator_id_by_key.get(
                (
                    relationship["target_type"],
                    relationship["target_value"],
                )
            )

            if source_id is None or target_id is None:
                continue

            saved_relationships.append(
                {
                    **relationship,
                    "source_indicator_id": source_id,
                    "target_indicator_id": target_id,
                }
            )

        metadata = dict(document.raw_metadata or {})
        metadata["indicator_extraction"] = {
            "version": 2,
            "extracted_at": datetime.now(timezone.utc).isoformat(),
            "indicator_count": len(saved_indicators),
            "indicators": saved_indicators,
            "relationship_count": len(saved_relationships),
            "relationships": saved_relationships,
        }

        document.raw_metadata = metadata
        session.commit()

        return {
            "document_id": document_id,
            "indicators_found": len(saved_indicators),
            "relationships_found": len(saved_relationships),
            "indicators": saved_indicators,
            "relationships": saved_relationships,
        }
