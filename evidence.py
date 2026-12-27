"""Local checks for citations produced by a transcript analysis model."""

from dataclasses import dataclass
import re


@dataclass(frozen=True)
class Citation:
    utterance_id: str
    quote: str
    speaker_id: str


def normalize_span(value: str) -> str:
    return re.sub(r"\s+", "", value).strip().lower()


def validate_evidence(utterances: list[dict], windows: list[dict],
                      results: list[list[Citation]]) -> list[Citation]:
    """Verify a complete run in order. A failed check invalidates the whole run."""
    if len(windows) != len(results):
        raise ValueError("missing or extra window result")
    verified = []
    seen = set()
    next_start = 0
    for window, citations in zip(windows, results):
        start = window["owned_start_idx"]
        end = window["owned_end_idx"]
        if not (start == next_start and start < end <= len(utterances)):
            raise ValueError("ownership intervals must partition the transcript")
        next_start = end
        owned = {row["utterance_id"]: row for row in utterances[start:end]}
        for citation in citations:
            row = owned.get(citation.utterance_id)
            if row is None:
                raise ValueError("citation is outside the owned interval")
            if not citation.speaker_id or citation.speaker_id != row["speaker_id"]:
                raise ValueError("speaker does not match the source")
            span = normalize_span(citation.quote)
            if not span or span not in normalize_span(row["text"]):
                raise ValueError("quoted span not found in the source")
            key = (citation.utterance_id, span)
            if key not in seen:
                verified.append(citation)
                seen.add(key)
    if next_start != len(utterances):
        raise ValueError("missing transcript suffix")
    return verified
