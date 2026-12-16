"""ST2 · So có cặp bản trước ST2 (stretch/pre_st2, model quyết số) và bản sau ST2 (product/, code quyết số).

    python stretch/st2_compare.py        ghi results/stretch_st2.json

Chạy trên CÙNG manifest data/my_slice (3 seed) và thêm hai fixture công khai P1, P2 để có thêm bằng chứng.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LAB))

from logix.gen import canonical_sha, load_slice  # noqa: E402
from logix.harness import load_parts, run_slice  # noqa: E402
from starter.attribution import failure_table  # noqa: E402
from starter.compare import compare_runs  # noqa: E402
from starter.full_chain import summarize_runs  # noqa: E402

PACKS = {"my_slice": LAB / "data" / "my_slice", "P1": LAB / "tests" / "fixtures" / "P1",
         "P2": LAB / "tests" / "fixtures" / "P2"}
KEEP = ("pass_at_1", "pass_hat_k", "pass_hat_k_ci95", "total_cost_vnd", "cost_per_solved_vnd", "latency_p95_ms")


def main() -> int:
    pre, post = load_parts("stretch.pre_st2"), load_parts("product")
    out = {}
    for name, path in PACKS.items():
        pack = load_slice(path)
        sha = canonical_sha({"world": pack["world"], "cases": pack["cases"], "manifest": pack["manifest"]})
        frozen = (path / "manifest.sha256").read_text(encoding="utf-8").strip()
        tb, ta = run_slice(pack, pre), run_slice(pack, post)
        sb, sa = summarize_runs(tb), summarize_runs(ta)
        out[name] = {"manifest_sha256": sha,
                     "pre_st2": {**{k: sb[k] for k in KEEP}, "table": failure_table(tb)},
                     "post_st2": {**{k: sa[k] for k in KEEP}, "table": failure_table(ta)},
                     "compare": compare_runs(sb, sa, sha, sha, frozen)}
        c = out[name]["compare"]
        print(f"{name:9} pass^3 {sb['pass_hat_k']:.3f} -> {sa['pass_hat_k']:.3f}  "
              f"DECIDE {out[name]['pre_st2']['table']['DECIDE']} -> {out[name]['post_st2']['table']['DECIDE']}  "
              f"fixed={c['paired']['fixed']} broken={c['paired']['broken']} p={c['mcnemar_p']}  "
              f"cost/solved {sb['cost_per_solved_vnd']} -> {sa['cost_per_solved_vnd']}")
    (LAB / "results").mkdir(exist_ok=True)
    (LAB / "results" / "stretch_st2.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
