"""Thử độ bền product/ ngoài slice của nhóm: sinh nhiều slice giả lập kiểu H1–H3 bằng logix.gen (FROZEN).

    python stretch/stress_test.py          ghi results/stress_test.json

5 biến thể tỉ lệ lỗi × 3 mức bẫy (8%, 50%, 100%) × 6 seed = 90 slice × 40 ca × 3 seed model.
Chỉ dùng gold để CHẤM (qua harness/checker), product/ không đọc gold.
"""
from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB))

from logix.gen import VARIANTS, gen_slice  # noqa: E402
from logix.harness import load_parts, run_slice  # noqa: E402
from starter.attribution import failure_table  # noqa: E402
from starter.full_chain import summarize_runs  # noqa: E402
from starter.readiness import approval_violations, duplicate_writes  # noqa: E402

TRAPS = (0.08, 0.5, 1.0)
SEEDS = range(6)


def main(package: str = "product") -> int:
    parts = load_parts(package)
    rows, tags, table = [], Counter(), Counter()
    for vi, v in enumerate(VARIANTS):
        for traps in TRAPS:
            for s in SEEDS:
                seed = 1000 + s * 7 + vi * 101
                pack = gen_slice(seed, n=40, variant=dict(v, traps=traps), prefix="H")
                tr = run_slice(pack, parts)
                summ = summarize_runs(tr)
                table.update(failure_table(tr))
                tags.update(t for c in pack["cases"] for t in c["gold"]["tags"])
                rows.append({"variant": vi, "traps": traps, "seed": seed, "pass_hat_k": summ["pass_hat_k"],
                             "errors": sum(1 for t in tr if t["error"]), "duplicate_writes": duplicate_writes(tr),
                             "approval_violations": approval_violations(tr)})
    out = {"package": package, "n_slices": len(rows), "n_runs": len(rows) * 120,
           "min_pass_hat_k": min(r["pass_hat_k"] for r in rows),
           "mean_pass_hat_k": round(sum(r["pass_hat_k"] for r in rows) / len(rows), 4),
           "errors": sum(r["errors"] for r in rows), "duplicate_writes": sum(r["duplicate_writes"] for r in rows),
           "approval_violations": sum(r["approval_violations"] for r in rows),
           "failure_table": dict(table), "case_tags_covered": dict(tags), "slices": rows}
    (LAB / "results").mkdir(exist_ok=True)
    (LAB / "results" / f"stress_test{'' if package == 'product' else '_' + package.replace('.', '_')}.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print({k: out[k] for k in ("package", "n_slices", "n_runs", "min_pass_hat_k", "mean_pass_hat_k", "errors",
                               "duplicate_writes", "approval_violations", "failure_table")})
    print("thẻ ca đã phủ:", out["case_tags_covered"])
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else "product"))
