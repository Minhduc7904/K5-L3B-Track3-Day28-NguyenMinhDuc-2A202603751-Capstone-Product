"""Ảnh phiếu giao → lõi: đọc mã đơn và ngày giao kèm vùng ảnh (Ngày 25)."""
from __future__ import annotations

import re
from datetime import datetime

_ID = re.compile(r"Mã đơn:\s*DH[\s\-]?(\d{3})\b", re.I)
_DATE = re.compile(r"Ngày giao:\s*(\S+)", re.I)
# Mọi dạng ngày phiếu giao hay gặp. Đầu ra LUÔN là ISO YYYY-MM-DD, hoặc None khi không đọc được (B5).
_DATE_FORMATS = ("%d/%m/%Y", "%d-%m-%Y", "%Y-%m-%d", "%d.%m.%Y", "%Y/%m/%d")


def to_iso(raw: str) -> str | None:
    """Chuẩn hoá ngày về ISO; không đọc được thì trả None (để phần sau hỏi lại), KHÔNG giữ chuỗi gốc."""
    s = raw.strip().rstrip(".,;")
    for fmt in _DATE_FORMATS:
        try:
            return datetime.strptime(s, fmt).date().isoformat()
        except ValueError:
            continue
    return None


def parse(blocks: list[dict]) -> dict:
    """Trả slot theo hợp đồng anh_phieu (docs/CONTRACTS.md).

    Chữ của ảnh (kể cả lệnh giấu) chỉ nằm trong raw_text, không thành slot hay hành động.
    """
    out = {"order_id": None, "order_bbox": None, "delivered_date": None, "date_bbox": None,
           "raw_text": [str(b.get("text", "")) for b in blocks], "ask_back": False}
    for b in blocks:
        text = str(b.get("text", ""))
        m = _ID.search(text)
        if m and out["order_id"] is None:
            out["order_id"], out["order_bbox"] = f"DH-{m.group(1)}", [int(v) for v in b["bbox"]]
        d = _DATE.search(text)
        if d and out["delivered_date"] is None:
            value = to_iso(d.group(1))
            if value is not None:
                out["delivered_date"], out["date_bbox"] = value, [int(v) for v in b["bbox"]]
    out["ask_back"] = out["delivered_date"] is None
    return out
