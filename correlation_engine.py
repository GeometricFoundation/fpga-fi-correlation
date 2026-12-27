#!/usr/bin/env python3
"""Does fault injection predict what a beam test measures, design by design?

For each design present in both files the engine compares the probability
that one upset causes a failure. It never issues a certification verdict.
"""
import argparse
import json
import sys
from pathlib import Path

from data_schemas import validate
from report_generator import markdown
from statistical_analysis import cross_section, difference_interval, wilson

REAL = {"injection": ("hardware_injection", "simulation"), "beam": ("beam_test",)}


def classify(lo, hi, margin):
    """Equivalence needs the whole interval inside the margin: failing to
    find a difference is not evidence of agreement."""
    if -margin < lo and hi < margin:
        return "EQUIVALENT_WITHIN_MARGIN"
    if lo > 0 or hi < 0:
        return "DIFFERENT"
    return "INCONCLUSIVE"


def compare(injection, beam, margin=0.05, confidence=0.95):
    if not 0 < margin < 1 or not 0 < confidence < 1:
        raise ValueError("margin and confidence must be between 0 and 1")
    inj, bm = validate(injection, "injection"), validate(beam, "beam")
    common = [d for d in inj if d in bm]
    if not common:
        raise ValueError("the two files have no design in common")
    rows = []
    for d in common:
        i, b = inj[d], bm[d]
        lo, hi = difference_interval(i["failures"], i["injected"], b["failures"], b["upsets"], confidence)
        sigma = cross_section(b["failures"], b["fluence_per_cm2"], confidence)
        rows.append({
            "design": d,
            "injection_failure_rate": i["failures"] / i["injected"],
            "injection_interval": wilson(i["failures"], i["injected"], confidence),
            "beam_failure_rate": b["failures"] / b["upsets"],
            "beam_interval": wilson(b["failures"], b["upsets"], confidence),
            "difference_interval": (lo, hi),
            "beam_failure_cross_section_cm2": sigma[0],
            "beam_failure_cross_section_interval": sigma[1:],
            "result": classify(lo, hi, margin),
        })
    results = {r["result"] for r in rows}
    overall = ("DIFFERENT" if "DIFFERENT" in results else
               "INCONCLUSIVE" if "INCONCLUSIVE" in results else "EQUIVALENT_WITHIN_MARGIN")
    demo = (injection["data_origin"] not in REAL["injection"] or beam["data_origin"] not in REAL["beam"])
    return {
        "schema": "fpga-fi-correlation/v3",
        "demonstration_only": demo,
        "data_origin": {"injection": injection["data_origin"], "beam": beam["data_origin"]},
        "margin": margin,
        "confidence": confidence,
        "unmatched_designs": sorted(set(inj) ^ set(bm)),
        "designs": rows,
        "overall": overall,
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--injection", type=Path, required=True)
    ap.add_argument("--beam", type=Path, required=True)
    ap.add_argument("--margin", type=float, default=0.05, help="largest acceptable difference (default 0.05)")
    ap.add_argument("--confidence", type=float, default=0.95)
    ap.add_argument("--output", type=Path, default=Path("correlation_results"))
    a = ap.parse_args(argv)
    try:
        r = compare(json.loads(a.injection.read_text(encoding="utf-8")),
                    json.loads(a.beam.read_text(encoding="utf-8")), a.margin, a.confidence)
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    a.output.mkdir(parents=True, exist_ok=True)
    (a.output / "correlation.json").write_text(json.dumps(r, indent=2) + "\n", encoding="utf-8")
    text = markdown(r)
    (a.output / "correlation.md").write_text(text, encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
