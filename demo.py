"""A synthetic transcript with the answer just across a window boundary."""

from evidence import Citation, validate_evidence
from windowing import split_windows


def example():
    utterances = [
        dict(utterance_id="u1", speaker_id="A", text="约在哪天？", start_ms=0, end_ms=900),
        dict(utterance_id="u2", speaker_id="B", text="改到周五行吗？", start_ms=1000, end_ms=2300),
        dict(utterance_id="u3", speaker_id="A", text="可以。", start_ms=2500, end_ms=2900),
        dict(utterance_id="u4", speaker_id="B", text="那就周五见。", start_ms=3500, end_ms=4400),
    ]
    windows = split_windows(utterances, max_duration_ms=5000, max_utterances=2,
                            context_before_ms=400, context_after_ms=400)
    return utterances, windows


def main():
    rows, windows = example()
    for window in windows:
        context = rows[window["context_start_idx"]:window["context_end_idx"]]
        owned = rows[window["owned_start_idx"]:window["owned_end_idx"]]
        print(f"窗口 {window['ordinal']}  可读  " + " ".join(u["text"] for u in context))
        print("        可引用  " + " ".join(u["utterance_id"] for u in owned))
    answer = Citation("u3", "可以", "A")
    try:
        validate_evidence(rows, windows, [[answer], []])
    except ValueError as exc:
        print("窗口 1 引用 u3 被拒绝 —", exc)
    result = validate_evidence(rows, windows, [[], [answer, answer]])
    print("窗口 2 两次引用 u3，去重后保留", len(result), "条。")


if __name__ == "__main__":
    main()
