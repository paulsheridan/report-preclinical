from __future__ import annotations

import csv
from io import StringIO


class UnsupportedArtifactTypeError(Exception):
    pass


def extract_text_from_uploaded_file(file_obj, mime_type: str) -> str:
    if mime_type in {"text/plain", "text/csv", "application/csv"}:
        return _decode_bytes(file_obj.read())

    if mime_type in {
        "application/vnd.ms-excel",
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    }:
        raw = _decode_bytes(file_obj.read())
        rows = list(csv.reader(StringIO(raw)))
        return "\n".join([", ".join(row) for row in rows])

    if mime_type == "application/pdf":
        raise UnsupportedArtifactTypeError(
            "PDF parsing adapter not installed yet. Add a provider integration in sprint 2."
        )

    if mime_type in {
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "application/msword",
    }:
        raise UnsupportedArtifactTypeError(
            "DOCX/DOC parsing adapter not installed yet. Add a provider integration in sprint 2."
        )

    raise UnsupportedArtifactTypeError(f"Unsupported MIME type: {mime_type or 'unknown'}")


def _decode_bytes(payload: bytes) -> str:
    try:
        return payload.decode("utf-8")
    except UnicodeDecodeError:
        return payload.decode("latin-1", errors="replace")
