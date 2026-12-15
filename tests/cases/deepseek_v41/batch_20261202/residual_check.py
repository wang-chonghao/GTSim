"""Post-hoc Flash 1017 diagnostic. Never change a DSL, timing report or hardware profile.

Reads the local comparison JSON (one row per case). Quantization and Sinkhorn
must come from the same timing convention. Exclude both token counts and every
other example of the tested implementation from the training set.
"""
import argparse
import json
from math import isfinite
from pathlib import Path
from statistics import median, mean


def family(name):
    if name.startswith("quant_"):
        return "quant"
    if name.startswith("qdq_"):
        if "_fp4_" in name:
            return "qdq_fp4"
        if "_fp8_" in name:
            return "qdq_fp8"
    if name.startswith("sinkhorn_"):
        return "sinkhorn"
    raise ValueError(f"Unknown implementation {name}")


def evaluate(rows):
    samples = {}
    for r in rows:
        if r["group"] not in ("Quant", "Sinkhorn"):
            continue
        k = r["case"]
        label = family(k)
        if (label == "sinkhorn") != (r["group"] == "Sinkhorn"):
            raise ValueError(f"Wrong group {k}")
        if r.get("ref") or k in samples:
            raise ValueError(f"Non-independent sample {k}")
        actual, predicted = r["hot"], r["final"]
        if not all(type(v) in (int, float) and isfinite(v) and v > 0 for v in (actual, predicted)):
            raise ValueError(f"Invalid time {k}")
        samples[k] = (label, actual, predicted)
    groups = {"quant", "qdq_fp4", "qdq_fp8", "sinkhorn"}
    if {v[0] for v in samples.values()} != groups:
        raise ValueError("All four implementation groups required")

    result = {}
    for target in sorted(groups):
        train = {k: a-p for k, (g,a,p) in samples.items() if g not in (target, "sinkhorn")}
        gap = median(train.values())
        held = {k: (a,p) for k, (g,a,p) in samples.items() if g == target}
        if any(p+gap <= 0 for _,p in held.values()):
            raise ValueError("Invalid shifted time")
        def mape(delta):
            return 100 * mean(abs((p+delta)/a-1) for a,p in held.values())
        result[target] = dict(training=sorted(train), held_out=sorted(held), median_gap_us=gap,
                              original_mape=mape(0), diagnostic_mape=mape(gap))
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("table", type=Path, help="flash.json with hot and final in microseconds")
    args = parser.parse_args()
    print(json.dumps(evaluate(json.loads(args.table.read_bytes())), indent=2, allow_nan=False))
