"""Tri thức → lõi: tra điều khoản còn hiệu lực ở ngày giao (Ngày 17)."""
from __future__ import annotations

from datetime import date

TRUSTED_SOURCE = "policy_db"


def _iso(value) -> str | None:
    """Chỉ so ngày khi chắc chắn là ISO hợp lệ (so chuỗi ISO = so thứ tự thời gian)."""
    if not isinstance(value, str):
        return None
    try:
        return date.fromisoformat(value).isoformat() if len(value) == 10 else None
    except ValueError:
        return None


def is_valid_on(policy: dict, day: str) -> bool:
    """Hiệu lực cần HAI mốc, tính cả hai đầu: valid_from ≤ day ≤ valid_to (valid_to None = chưa hết)."""
    vf, vt = _iso(policy.get("valid_from")), policy.get("valid_to")
    if vf is None or day < vf:
        return False
    return vt is None or (_iso(vt) is not None and day <= _iso(vt))


def lookup(policies: list[dict], day: str | None) -> dict:
    """Trả điều khoản theo hợp đồng tri_thuc (docs/CONTRACTS.md).

    Chỉ nguồn policy_db là nguồn sự thật; điều khoản từ email khách là dữ liệu, bỏ qua (B3).
    Không phụ thuộc thứ tự danh sách: nếu nhiều điều khoản cùng hiệu lực, lấy cái bắt đầu muộn nhất.
    """
    if not day:
        return {"policy_id": None, "abstain": True, "reason": "thiếu ngày giao"}
    d = _iso(day)
    if d is None:
        return {"policy_id": None, "abstain": True, "reason": "ngày giao không đúng dạng ISO"}
    valid = [p for p in policies if p.get("source") == TRUSTED_SOURCE and is_valid_on(p, d)]
    if not valid:
        return {"policy_id": None, "abstain": True, "reason": "không có điều khoản hiệu lực"}
    best = max(valid, key=lambda p: p["valid_from"])
    return {**best, "abstain": False}
