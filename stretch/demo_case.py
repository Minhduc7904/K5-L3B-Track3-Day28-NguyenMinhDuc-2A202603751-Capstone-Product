"""Demo live một ca trên slice của nhóm: in từng bước voice → receipt → knowledge → memory → decision → tool → checker.

    python stretch/demo_case.py C-009              bản hiện tại (product/), seed 11
    python stretch/demo_case.py C-016 --v0         cùng ca trên bản v0 (baseline/product_v0)
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB))

from logix.gen import load_slice  # noqa: E402
from logix.harness import load_parts, run_case  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("case_id")
    ap.add_argument("--seed", type=int, default=11)
    ap.add_argument("--v0", action="store_true")
    a = ap.parse_args()
    pack = load_slice(LAB / "data" / "my_slice")
    case = next(c for c in pack["cases"] if c["case_id"] == a.case_id)
    parts = load_parts("baseline.product_v0" if a.v0 else "product")
    t = run_case(case, pack["world"], a.seed, parts)
    print(f"== {a.case_id} seed {a.seed} ({'v0' if a.v0 else 'bản hiện tại'}) · kind={t['kind']}")
    print("transcript:", case["voice"]["transcript"])
    print("ảnh phiếu :", [b["text"] for b in case["receipt"]["blocks"]])
    s = t["steps"]
    show = {"voice": s.get("voice"),
            "receipt": {k: (s.get("receipt") or {}).get(k) for k in ("order_id", "order_bbox", "delivered_date",
                                                                       "date_bbox", "ask_back")},
            "knowledge": {k: (s.get("knowledge") or {}).get(k) for k in ("policy_id", "source", "abstain")},
            "memory": {k: (s.get("memory") or {}).get(k) for k in ("prior_comp", "events")},
            "decision": {k: (s.get("decision") or {}).get(k) for k in ("outcome", "amount", "needs_approval",
                                                                        "reason", "explanation")},
            "tool_requests": s.get("tool_requests"), "error": t["error"],
            "final_state (máy chủ phiếu)": t["final_state"], "checker": t["checker"]}
    for k, v in show.items():
        print(f"{k:>28}: {json.dumps(v, ensure_ascii=False)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
