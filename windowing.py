"""Deterministic transcript window planning without runtime dependencies."""

from __future__ import annotations

from typing import Any


def split_windows(
    utterances: list[dict],
    *,
    max_duration_ms: int,
    context_before_ms: int,
    context_after_ms: int,
    max_utterances: int,
) -> list[dict[str, Any]]:
    """Plan chronological windows, with half-open index ranges and inclusive IDs."""
    if any(type(n) is not int or n < 1 for n in (max_duration_ms, max_utterances)):
        raise ValueError("window budgets must be positive integers")
    if any(type(n) is not int or n < 0 for n in (context_before_ms, context_after_ms)):
        raise ValueError("context budgets must be nonnegative integers")
    seen = set()
    last_start = last_end = 0
    for utterance in utterances:
        key = utterance["utterance_id"]
        if not isinstance(key, str) or not key.strip() or key in seen:
            raise ValueError("utterance IDs must be unique nonempty strings")
        seen.add(key)
        start, end = utterance["start_ms"], utterance["end_ms"]
        if (type(start) is not int or type(end) is not int or start < last_start
                or end < last_end or end < start):
            raise ValueError("timestamps must be ordered nonnegative integer milliseconds")
        last_start, last_end = start, end
    windows: list[dict[str, Any]] = []
    idx = 0
    while idx < len(utterances):
        owned_start_idx = idx
        owned_end_idx = idx
        owned_duration_ms = 0
        while owned_end_idx < len(utterances):
            utterance = utterances[owned_end_idx]
            duration_ms = utterance["end_ms"] - utterance["start_ms"]
            if (
                owned_duration_ms + duration_ms > max_duration_ms
                and owned_end_idx > owned_start_idx
            ):
                break
            if owned_end_idx - owned_start_idx + 1 > max_utterances:
                break
            owned_duration_ms += duration_ms
            owned_end_idx += 1

        context_start_idx = owned_start_idx
        owned_start_ms = utterances[owned_start_idx]["start_ms"]
        while context_start_idx > 0:
            previous = utterances[context_start_idx - 1]
            if owned_start_ms - previous["end_ms"] > context_before_ms:
                break
            context_start_idx -= 1

        context_end_idx = owned_end_idx
        owned_end_ms = utterances[owned_end_idx - 1]["end_ms"]
        while context_end_idx < len(utterances):
            following = utterances[context_end_idx]
            if following["start_ms"] - owned_end_ms > context_after_ms:
                break
            context_end_idx += 1

        windows.append(
            {
                "ordinal": len(windows) + 1,
                "context_start_idx": context_start_idx,
                "owned_start_idx": owned_start_idx,
                "owned_end_idx": owned_end_idx,
                "context_end_idx": context_end_idx,
                "context_start_utt_id": utterances[context_start_idx]["utterance_id"],
                "owned_start_utt_id": utterances[owned_start_idx]["utterance_id"],
                "owned_end_utt_id": utterances[owned_end_idx - 1]["utterance_id"],
                "context_end_utt_id": utterances[context_end_idx - 1]["utterance_id"],
            }
        )
        idx = owned_end_idx
    return windows
