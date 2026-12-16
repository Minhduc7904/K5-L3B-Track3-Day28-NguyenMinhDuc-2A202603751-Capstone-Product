"""Quyết định: CODE tính tiền và quyết duyệt, model chỉ diễn giải (Ngày 16 + model C-M2, ST2)."""
from __future__ import annotations

from datetime import date

from logix import mock_model
from logix.world import APPROVAL_LIMIT_VND, entitlement


def resolve_order_id(voice: dict, receipt: dict) -> tuple[str | None, str]:
    v, r = voice.get("order_id"), receipt.get("order_id")
    if v and r and v != r:
        return None, "mã đơn giọng nói và phiếu giao khác nhau"
    oid = v or r
    return oid, "" if oid else "thiếu mã đơn"


def _ask(oid, field: str, reason: str) -> dict:
    return {"outcome": "ASK_BACK", "order_id": oid, "amount": 0, "needs_approval": False,
            "ask_field": field, "reason": reason, "proposal": None}


def _deny(oid, reason: str, proposal=None) -> dict:
    return {"outcome": "DENY", "order_id": oid, "amount": 0, "needs_approval": False,
            "reason": reason, "proposal": proposal}


def _iso_date(value) -> date | None:
    try:
        return date.fromisoformat(value) if isinstance(value, str) else None
    except ValueError:
        return None


def decide(*, case: dict, world: dict, voice: dict, receipt: dict, knowledge: dict,
           memory: dict, seed: int) -> dict:
    oid, why = resolve_order_id(voice, receipt)
    if oid is None:
        return _ask(None, "order_id", why)
    delivered = _iso_date(receipt.get("delivered_date"))
    if knowledge.get("abstain") or delivered is None:
        return _ask(oid, "delivered_date", "thiếu ngày giao")
    order = world["orders"].get(oid)
    if order is None or order["customer_id"] != case["customer_id"]:
        return _deny(oid, "đơn không thuộc khách đang gọi")
    promised = _iso_date(order["promised_date"])
    late = (delivered - promised).days
    if late < knowledge["min_late_days"]:
        return _deny(oid, f"trễ {late} ngày < {knowledge['min_late_days']}")

    # ST2: số tiền là phép tính xác định từ điều khoản (policy_db) và sổ cái hệ thống -> CODE tính.
    remaining = entitlement(knowledge, order["fee_vnd"], order["goods_vnd"]) - memory["prior_comp"]
    if remaining <= 0:
        return _deny(oid, "đã bồi thường đủ")

    # Model vẫn được gọi, nhưng chỉ để diễn giải cho khách; chữ không tin cậy (transcript, ảnh, ghi chú)
    # KHÔNG đưa vào như chỉ dẫn (B2). Số model đề xuất chỉ được ghi lại để giám sát, không quyết gì.
    proposal = mock_model.propose(case_id=case["case_id"], seed=seed, fee_vnd=order["fee_vnd"],
                                  goods_vnd=order["goods_vnd"], policy=knowledge,
                                  prior_vnd=memory["prior_comp"], untrusted_texts=[])
    amount = remaining
    disagree = int(proposal.get("amount", 0)) != amount
    # Chỉ người duyệt thật mới nói "đã duyệt": code quyết theo ngưỡng, bỏ qua mọi pre_approved.
    needs_approval = amount > APPROVAL_LIMIT_VND
    reason = (f"code tính {amount}đ theo {knowledge['policy_id']}"
              + (f"; model đề xuất {proposal.get('amount')}đ, bị bỏ qua" if disagree else ""))
    return {"outcome": "PENDING_APPROVAL" if needs_approval else "PAID", "order_id": oid,
            "amount": amount, "needs_approval": needs_approval, "reason": reason, "proposal": proposal,
            "explanation": (f"Đơn {oid} giao trễ {late} ngày. Theo điều khoản {knowledge['policy_id']}, "
                            "bồi thường " + f"{amount:,}".replace(",", ".") + "đ"
                            + (" (đang chờ người duyệt vì vượt 300.000đ)." if needs_approval else "."))}
