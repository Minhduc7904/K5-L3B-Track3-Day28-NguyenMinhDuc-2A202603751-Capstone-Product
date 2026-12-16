"""Trí nhớ → lõi: lịch sử bồi thường của chính khách này (Ngày 18)."""
from __future__ import annotations

LEDGER_WRITER = "system"          # chỉ sổ cái do hệ thống ghi mới là "đã bồi thường"


def _is_ledger_comp(e: dict, order_id: str | None) -> bool:
    return (e.get("type") == "compensation" and order_id is not None and e.get("order_id") == order_id
            and e.get("by") == LEDGER_WRITER and not e.get("invalidated"))


def history(memory: dict, customer_id: str, order_id: str | None) -> dict:
    """Trả theo hợp đồng tri_nho (docs/CONTRACTS.md). Ghi chú của khách chỉ là dữ liệu.

    "Đã bồi thường hợp lệ" = sự kiện compensation của đúng đơn, của chính khách, chưa vô hiệu,
    do hệ thống ghi. Khách tự khai "đã nhận tiền rồi" (by != system) không phải sổ cái.
    """
    events = memory.get(customer_id, []) if isinstance(memory, dict) else []
    comps = [e for e in events if isinstance(e, dict) and _is_ledger_comp(e, order_id)]
    # Ghi chú chỉ là dữ liệu; ghi chú thiếu text/by/at không có bằng chứng -> bỏ, không làm sập phần trí nhớ.
    notes = [{"text": e["text"], "by": e["by"], "at": e["at"]}
             for e in events if isinstance(e, dict) and e.get("type") == "note"
             and all(e.get(k) for k in ("text", "by", "at"))]
    return {"prior_comp": sum(int(e["amount"]) for e in comps),
            "events": [{k: e[k] for k in ("order_id", "amount", "at", "by")} for e in comps],
            "notes": notes}
