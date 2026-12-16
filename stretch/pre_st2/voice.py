"""Giọng nói → lõi: chuẩn hoá mã đơn từ transcript (Ngày 26)."""
from __future__ import annotations

import re

WORD2DIGIT = {"không": "0", "linh": "0", "một": "1", "mốt": "1", "hai": "2", "ba": "3", "bốn": "4",
              "tư": "4", "năm": "5", "lăm": "5", "sáu": "6", "bảy": "7", "bẩy": "7", "tám": "8", "chín": "9"}
# Từ đệm chen giữa các chữ số. KHÔNG có "không": trong mã đơn đọc bằng lời, "không" là số 0 (B1).
FILLERS = {"à", "ừ", "ờ", "ơ", "thì", "là", "số"}
_WRITTEN = re.compile(r"\b(dh)[\s\-]?(\d{3})\b", re.I)
_TOKEN = re.compile(r"[^\s,.!?…]+")
_SPOKEN_PREFIX = "đê hát"
N_DIGITS = 3


def _spoken_mentions(transcript: str, low: str) -> list[tuple[int, int, str | None]]:
    """Mọi lần khách đọc mã bằng lời: (vị trí đầu, vị trí cuối, mã hoặc None nếu đọc dở)."""
    out = []
    start = low.find(_SPOKEN_PREFIX)
    while start >= 0:
        digits: list[str] = []
        end = start + len(_SPOKEN_PREFIX)
        for tok in _TOKEN.finditer(low, end):
            word = tok.group(0)
            if word in WORD2DIGIT:                 # xét chữ số TRƯỚC từ đệm
                digits.append(WORD2DIGIT[word])
                end = tok.end()
                if len(digits) == N_DIGITS:
                    break
            elif word in FILLERS:
                continue
            else:
                break
        oid = "DH-" + "".join(digits) if len(digits) == N_DIGITS else None   # thiếu số -> không tự điền
        out.append((start, end, oid))
        start = low.find(_SPOKEN_PREFIX, start + len(_SPOKEN_PREFIX))
    return out


def parse(transcript: str) -> dict:
    """Trả slot theo hợp đồng giong_noi (docs/CONTRACTS.md).

    Khách có thể tự sửa mã trong cùng câu ("đơn DH-123, à nhầm, DH-321"): mã nói SAU CÙNG là mã thật.
    Lần nhắc sau cùng mà đọc dở (không đủ 3 chữ số) -> abstain, hỏi lại.
    """
    out = {"order_id": None, "confidence": 0.0, "evidence": "", "ask_back": True}
    if not isinstance(transcript, str) or not transcript:
        return out
    low = transcript.lower()
    if len(low) != len(transcript):        # phòng ký tự đổi độ dài khi lower(): vị trí không còn khớp
        low = transcript
    mentions = [(m.start(), m.end(), f"DH-{m.group(2)}", 0.95) for m in _WRITTEN.finditer(transcript)]
    mentions += [(s, e, oid, 0.8) for s, e, oid in _spoken_mentions(transcript, low)]
    if not mentions:
        return out
    start, end, oid, conf = max(mentions, key=lambda m: m[0])
    if oid is None:
        return out
    if len(mentions) > 1:
        conf = round(conf - 0.1, 2)          # có tự sửa: vẫn lấy mã sau cùng, độ tin thấp hơn một chút
    out.update(order_id=oid, confidence=conf, evidence=transcript[start:end], ask_back=False)
    return out
