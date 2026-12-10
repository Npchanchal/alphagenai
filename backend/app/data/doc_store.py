"""Phase 2 — document store (JSON-backed) with content-hash dedupe.

With ``INTELLENS_DATA_DIR`` set, long filing text lives in one file per
document under ``doc_text/``; ``documents.json`` keeps metadata and a preview.
Per-company and single-document reads return the full text; corpus-wide
listings return the preview so memory stays bounded.
"""

from __future__ import annotations

import hashlib
import json
import os
from collections import OrderedDict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional
from uuid import uuid4

from app.data.store_lock import locked

_PACKAGED = Path(__file__).with_name("documents.json")
_PATH = _PACKAGED
_DOCS: Optional[Dict[str, Any]] = None
# Lookups by url_key, content hash and (hash, company). Rebuilt when the document
# list is replaced or changes length behind our back; upserts keep them current.
_INDEX: Dict[str, Any] = {"of": None, "len": -1}


def _overlay_path() -> Optional[Path]:
    env = os.environ.get("INTELLENS_DATA_DIR", "").strip()
    return Path(env) / "documents.json" if env else None


def _write_path() -> Path:
    return _overlay_path() or _PACKAGED


EXTERNAL_TEXT_MIN = 4000
PREVIEW_CHARS = 4000
_TEXT_CACHE: "OrderedDict[str, str]" = OrderedDict()
_TEXT_CACHE_MAX = 64


def _text_dir() -> Optional[Path]:
    overlay = _overlay_path()
    return overlay.parent / "doc_text" if overlay else None


def _keep_raw(raw_sha: str, raw_bytes: bytes) -> None:
    """Keep the file as served under ``doc_raw/<sha256>`` on a data volume (synced to object storage)."""
    overlay = _overlay_path()
    if overlay is None or os.environ.get("INTELLENS_KEEP_RAW", "1").strip() == "0":
        return
    root = overlay.parent / "doc_raw"
    root.mkdir(parents=True, exist_ok=True)
    target = root / raw_sha
    if not target.exists():
        tmp = target.with_suffix(".tmp")
        tmp.write_bytes(raw_bytes)
        os.replace(tmp, target)


def _externalise(doc: Dict[str, Any]) -> bool:
    """Move long inline text to its own file. Returns True when the doc changed."""
    root = _text_dir()
    text = doc.get("text") or ""
    if root is None or doc.get("text_file") or len(text) <= EXTERNAL_TEXT_MIN:
        return False
    root.mkdir(parents=True, exist_ok=True)
    name = f"{doc.get('content_hash') or content_hash(text)}.txt"
    target = root / name
    if not target.exists():
        tmp = target.with_suffix(".tmp")
        tmp.write_text(text, encoding="utf-8")
        os.replace(tmp, target)
    doc["text_file"] = name
    doc["text_chars"] = len(text)
    doc["text"] = text[:PREVIEW_CHARS]
    return True


def _read_text(name: str) -> Optional[str]:
    if name in _TEXT_CACHE:
        _TEXT_CACHE.move_to_end(name)
        return _TEXT_CACHE[name]
    root = _text_dir()
    if root is None or not (root / name).exists():
        return None
    text = (root / name).read_text(encoding="utf-8")
    _TEXT_CACHE[name] = text
    while len(_TEXT_CACHE) > _TEXT_CACHE_MAX:
        _TEXT_CACHE.popitem(last=False)
    return text


def _text_from_archive(doc: Dict[str, Any]) -> Optional[str]:
    """NSE/BSE bucket copy, used when the volume file is missing. The volume file stays the first read."""
    if not doc.get("text_file"):
        return None
    from app.services.filing_archive import archived_text

    return archived_text(str(doc.get("doc_id") or ""))


def document_text(doc: Dict[str, Any]) -> str:
    """Full body of a listing row. Reads ``doc_text/`` directly, so it is safe off the store lock."""
    name = doc.get("text_file")
    root = _text_dir()
    if name and root is not None and (root / str(name)).exists():
        return (root / str(name)).read_text(encoding="utf-8")
    archived = _text_from_archive(doc)
    if archived:
        return archived
    return str(doc.get("text") or "")


def raw_file(raw_sha: Optional[str]) -> Optional[bytes]:
    """The file as served, from ``doc_raw/<sha256>``, or None when it was not kept."""
    overlay = _overlay_path()
    want = (raw_sha or "").strip().lower()
    if overlay is None or len(want) != 64 or not all(c in "0123456789abcdef" for c in want):
        return None
    path = overlay.parent / "doc_raw" / want
    return path.read_bytes() if path.is_file() else None


def _hydrate(doc: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    if not doc or not doc.get("text_file"):
        return doc
    full = _read_text(str(doc["text_file"]))
    if full is None:
        full = _text_from_archive(doc)
        if full:
            _TEXT_CACHE[str(doc["text_file"])] = full
            while len(_TEXT_CACHE) > _TEXT_CACHE_MAX:
                _TEXT_CACHE.popitem(last=False)
    if full is None:
        return doc
    out = dict(doc)
    out["text"] = full
    return out


@locked
def _load() -> Dict[str, Any]:
    global _DOCS
    if _DOCS is None:
        overlay = _overlay_path()
        path = overlay if overlay and overlay.exists() else _PACKAGED
        if path.exists():
            _DOCS = json.loads(path.read_text())
        else:
            _DOCS = {"documents": [], "versions": []}
        # Do not walk every doc on cold load — that blocked /api/meta for minutes
        # on the EFS corpus. New upserts still call _externalise; a one-shot
        # migrate can set INTELLENS_DOC_EXTERNALISE_ON_LOAD=1.
        if overlay is not None and os.environ.get("INTELLENS_DOC_EXTERNALISE_ON_LOAD", "").strip().lower() in (
            "1",
            "true",
            "yes",
        ):
            moved = [_externalise(d) for d in _DOCS.get("documents") or []]
            if any(moved):
                save()
    return _DOCS


def _index_doc(idx: Dict[str, Any], d: Dict[str, Any]) -> None:
    if d.get("url"):
        idx["url"].setdefault(url_key(d["url"]), d)
    h = d.get("content_hash")
    if h:
        idx["hash"].setdefault(h, d)
        idx["hash_co"].setdefault((h, d.get("company_id")), d)


@locked
def _index() -> Dict[str, Any]:
    docs = _load()["documents"]
    if _INDEX["of"] is not docs or _INDEX["len"] != len(docs):
        _INDEX.update(of=docs, len=0, url={}, hash={}, hash_co={})
        for d in docs:
            _index_doc(_INDEX, d)
        _INDEX["len"] = len(docs)
    return _INDEX


def _drop_index() -> None:
    _INDEX.update(of=None, len=-1)


@locked
def save() -> None:
    data = _load()
    path = _write_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    if _overlay_path() is not None:
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, separators=(",", ":")))
        os.replace(tmp, path)
    else:
        path.write_text(json.dumps(data, indent=2))


@locked
def reset_docs() -> None:
    global _DOCS
    _DOCS = {"documents": [], "versions": []}
    _TEXT_CACHE.clear()
    save()


def content_hash(text: str) -> str:
    return hashlib.sha256(text.strip().encode("utf-8")).hexdigest()


@locked
def upsert_document(
    *,
    company_id: str,
    doc_type: str,
    title: str,
    text: str,
    url: Optional[str] = None,
    date: str = "2025-01-01",
    source: str = "ingest",
    review_status: str = "pending",
    source_type: Optional[str] = None,
    period: Optional[str] = None,
    persist: bool = True,
    raw_bytes: Optional[bytes] = None,
    public_available_at: Optional[str] = None,
) -> Dict[str, Any]:
    """``persist=False`` defers the index write; the caller must call ``save()``.

    ``raw_bytes`` (the file as served) is hashed into ``raw_sha256`` so a later
    re-download can be checked byte for byte; ``public_available_at`` is when the
    exchange or regulator disseminated it (filing date when nothing finer is known).
    """
    from app.data.source_policy import resolve_source_type

    store = _load()
    h = content_hash(text)
    held = _index()["hash_co"].get((h, company_id))
    if held is not None:
        return _hydrate(held)  # dedupe
    st = source_type or resolve_source_type(doc_type=doc_type, source=source)
    raw_sha = hashlib.sha256(raw_bytes).hexdigest() if raw_bytes else None
    if raw_bytes:
        _keep_raw(raw_sha, raw_bytes)
    doc = {
        "doc_id": str(uuid4()),
        "company_id": company_id,
        "doc_type": doc_type,
        "title": title,
        "text": text,
        "url": url,
        "date": date,
        "source": source,
        "source_type": st,
        "period": period,
        "content_hash": h,
        "review_status": review_status,  # pending | accepted | rejected
        "version": 1,
        # Knowledge time. ``date`` is the filing date; a score may only use a
        # document from the moment we held it.
        "ingested_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "raw_sha256": raw_sha,
        "public_available_at": public_available_at or (date or None),
    }
    idx = _index()
    store["documents"].append(doc)
    _index_doc(idx, doc)
    idx["len"] = len(store["documents"])
    store["versions"].append({"doc_id": doc["doc_id"], "version": 1, "hash": h})
    if _externalise(doc):
        _TEXT_CACHE[doc["text_file"]] = text
    if persist:
        save()
    hydrated = _hydrate(doc)
    from app.services.notifications import note_filing

    note_filing(
        {
            "doc_id": hydrated.get("doc_id"),
            "company_id": hydrated.get("company_id"),
            "title": hydrated.get("title"),
            "doc_type": hydrated.get("doc_type"),
            "date": hydrated.get("date"),
            "review_status": hydrated.get("review_status"),
        }
    )
    return hydrated


def get_document(doc_id: str) -> Optional[Dict[str, Any]]:
    """Return one document by id, or None."""
    want = (doc_id or "").strip()
    if not want:
        return None
    for d in _load()["documents"]:
        if d.get("doc_id") == want:
            return _hydrate(d)
    return None


_META_KEYS = (
    "doc_id", "company_id", "doc_type", "title", "url", "date", "source_type",
    "period", "content_hash", "review_status", "version", "ingested_at",
    "raw_sha256", "public_available_at",
)


def _meta(d: Dict[str, Any]) -> Dict[str, Any]:
    return {k: d.get(k) for k in _META_KEYS}


def document_meta(doc_id: Optional[str]) -> Optional[Dict[str, Any]]:
    """Metadata only (hash, dates, URL). No filing text is read."""
    want = (doc_id or "").strip()
    if not want:
        return None
    return next((_meta(d) for d in _load()["documents"] if d.get("doc_id") == want), None)


def find_by_hash(content_hash: str) -> Optional[Dict[str, Any]]:
    want = (content_hash or "").strip().lower()
    if len(want) != 64:
        return None
    held = _index()["hash"].get(want)
    return _meta(held) if held is not None else None


_HOST_ALIASES = {
    "nsearchives.nseindia.com": "archives.nseindia.com",
    "beta.bseindia.com": "bseindia.com",
}


def url_key(url: Optional[str]) -> str:
    """One key per document: ignores scheme, www., archive-host aliases, #fragments, utm_ params."""
    from urllib.parse import urlparse

    raw = (url or "").strip()
    if not raw:
        return ""
    parts = urlparse(raw if "://" in raw else f"https://{raw}")
    host = (parts.hostname or "").lower()
    host = host[4:] if host.startswith("www.") else host
    host = _HOST_ALIASES.get(host, host)
    query = "&".join(
        sorted(q for q in parts.query.split("&") if q and not q.lower().startswith("utm_"))
    )
    path = parts.path.rstrip("/") or "/"
    return f"{host}{path}" + (f"?{query}" if query else "")


def find_by_url(url: Optional[str]) -> Optional[Dict[str, Any]]:
    """The stored document for this URL (any company), with full text, or None."""
    key = url_key(url)
    if not key:
        return None
    return _hydrate(_index()["url"].get(key))


def stored_preview(url: Optional[str]) -> Optional[str]:
    """None when the URL is not stored; the inline text otherwise ("" when the body lives in ``doc_text/``)."""
    held = _index()["url"].get(url_key(url)) if url else None
    if held is None:
        return None
    return "" if held.get("text_file") else str(held.get("text") or "")


_FILING_RANK = {"results": 0, "filing": 1, "ir_guidance": 2, "transcript": 3}


def recent_filings(limit: int = 8) -> List[Dict[str, Any]]:
    """Newest accepted filings, one row per source URL. Metric extracts are left out."""
    cap = max(1, min(int(limit or 8), 20))
    grouped: Dict[str, Dict[str, Any]] = {}
    for doc in _load()["documents"]:
        kind = str(doc.get("doc_type") or "")
        if doc.get("review_status") != "accepted" or kind not in _FILING_RANK:
            continue
        key = url_key(doc.get("url")) or str(doc.get("doc_id") or "")
        if not key:
            continue
        held = grouped.get(key)
        if held is None or _FILING_RANK[kind] < _FILING_RANK[str(held.get("doc_type") or "")]:
            grouped[key] = doc
    rows = list(grouped.values())
    rows.sort(key=lambda d: str(d.get("date") or d.get("ingested_at") or ""), reverse=True)
    return [_meta(d) for d in rows[:cap]]


def is_loaded() -> bool:
    """True when documents.json is already in memory (safe for request-path counters)."""
    return _DOCS is not None


def document_count(*, include_rejected: bool = True) -> Optional[int]:
    """Count without forcing a cold load of the corpus.

    A first ``_load()`` on a large EFS store can take minutes and starve the API
    worker. Homepage ``/api/meta`` must not trigger that; return ``None`` until
    some other path has already loaded the store.
    """
    if _DOCS is None:
        return None
    rows = _DOCS.get("documents") or []
    if include_rejected:
        return len(rows)
    return sum(1 for d in rows if d.get("review_status") != "rejected")


def list_documents(
    company_id: Optional[str] = None,
    doc_type: Optional[str] = None,
    include_rejected: bool = False,
    hydrate: Optional[bool] = None,
) -> List[Dict[str, Any]]:
    """Per-company lists carry full text; corpus-wide lists carry the preview."""
    if hydrate is None:
        hydrate = company_id is not None
    rows = _load()["documents"]
    out = []
    for d in rows:
        if not include_rejected and d.get("review_status") == "rejected":
            continue
        if company_id and d["company_id"] != company_id:
            continue
        if doc_type and d["doc_type"] != doc_type:
            continue
        out.append(_hydrate(d) if hydrate else d)
    return out


def company_document_counts(*, include_rejected: bool = False) -> Dict[str, int]:
    """How many stored filings each company has. Metadata only — no text read."""
    counts: Dict[str, int] = {}
    for d in _load()["documents"]:
        if not include_rejected and d.get("review_status") == "rejected":
            continue
        cid = d.get("company_id")
        if not cid:
            continue
        counts[cid] = counts.get(cid, 0) + 1
    return counts


@locked
def set_review_status(doc_id: str, status: str) -> Dict[str, Any]:
    store = _load()
    for d in store["documents"]:
        if d["doc_id"] == doc_id:
            d["review_status"] = status
            save()
            return _hydrate(d)
    raise KeyError(doc_id)


@locked
def patch_document(doc_id: str, **fields: Any) -> Dict[str, Any]:
    """Update selected fields on an existing document (period, url, review_status…)."""
    store = _load()
    for d in store["documents"]:
        if d["doc_id"] == doc_id:
            for k, v in fields.items():
                if v is not None:
                    d[k] = v
            if fields.get("url") is not None or fields.get("content_hash") is not None:
                _drop_index()
            save()
            return _hydrate(d)
    raise KeyError(doc_id)


@locked
def replace_text_for_url(
    url: str,
    text: str,
    *,
    first_only: bool = True,
    doc_type: Optional[str] = None,
    source: Optional[str] = None,
    title: Optional[str] = None,
) -> int:
    """Data correction: replace stored body for ``url_key`` (stub → real filing text).

    Updates the indexed document (first match) by default so ``find_by_url`` /
    store-only quote checks see the exhibit. Returns how many rows changed.
    """
    key = url_key(url)
    if not key or not (text or "").strip():
        return 0
    store = _load()
    h = content_hash(text)
    n = 0
    for d in store["documents"]:
        if url_key(d.get("url")) != key:
            continue
        d["text"] = text
        d["content_hash"] = h
        d.pop("text_file", None)
        d["text_chars"] = len(text)
        if doc_type:
            d["doc_type"] = doc_type
        if source:
            d["source"] = source
        if title:
            d["title"] = title
        _externalise(d)
        n += 1
        if first_only:
            break
    if n:
        _drop_index()
        save()
    return n


def seed_from_outcomes_and_transcripts() -> int:
    """Bootstrap store from GCI outcomes + sample transcripts (idempotent by hash)."""
    from app.data.seed import get_data
    from app.services.citations import span_offsets

    data = get_data()
    n = 0
    cos = {c["id"]: c for c in data["companies"]}
    for cid, rows in data.get("outcomes", {}).items():
        c = cos.get(cid, {})
        quality = c.get("data_quality") or "demo_structured"
        for o in rows:
            text = " ".join(
                filter(None, [o.get("guided_text"), o.get("quote_span"), o.get("source_ref")])
            )
            if not text.strip():
                continue
            status = "accepted" if quality == "hand_labeled" else "pending"
            doc = upsert_document(
                company_id=cid,
                doc_type="guidance",
                title=f"{o.get('period')} {o.get('metric')}",
                text=text,
                url=o.get("source_url"),
                date=o.get("as_of") or "2024-01-01",
                source=o.get("source_ref") or "outcome",
                review_status=status,
                period=o.get("period"),
            )
            if status == "accepted" and doc.get("review_status") != "accepted":
                doc = set_review_status(doc["doc_id"], "accepted")
            if not doc.get("period") and o.get("period"):
                doc = patch_document(doc["doc_id"], period=o.get("period"))
            start, end = span_offsets(doc.get("text") or text, o.get("quote_span"))
            if quality == "hand_labeled":
                o["doc_id"] = doc["doc_id"]
                if start is not None:
                    o["span_start"] = start
                    o["span_end"] = end
            n += 1
    for cid, text in data.get("sample_transcripts", {}).items():
        c = cos.get(cid, {})
        upsert_document(
            company_id=cid,
            doc_type="transcript",
            title=f"{c.get('ticker', cid)} sample concall",
            text=text,
            date="2025-04-18",
            source="sample_transcript",
            review_status="accepted" if c.get("data_quality") == "hand_labeled" else "pending",
            period="FY26",
        )
        n += 1
    from app.data.seed import save_data

    save_data()
    return n
