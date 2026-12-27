#!/usr/bin/env python3
"""Does the fault injection published for the Trikarenos chip agree with its beam tests?

  python3 trikarenos/analyse.py [--margin 0.05] [--output results]

A beam test does not count flip-flop upsets, so failures per upset cannot be
measured. It does count two visible effects of them: corrections by the
triple-core lockstep (TCLS) and failures. The share of failures among these
visible events needs neither the fluence nor the number of upsets, and the
injection campaign predicts it.
"""
import argparse
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from correlation_engine import classify  # noqa: E402
from statistical_analysis import cross_section, difference_interval, wilson  # noqa: E402


def load():
    return json.loads((HERE / "data.json").read_text(encoding="utf-8"))


def two_sided(k, n, p):
    """Exact binomial test: chance of a count at least as unlikely as k."""
    prob = [math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(n + 1)]
    return min(1.0, math.fsum(x for x in prob if x <= prob[k] * (1 + 1e-9)))


def events_needed(k1, n1, margin):
    """Beam events from which on equivalence can be shown, if the beam share
    equals the predicted one."""
    p, last = k1 / n1, 0
    for n in range(1, 20001):
        lo, hi = difference_interval(k1, n1, round(n * p), n)
        if not (-margin < lo and hi < margin):
            last = n
    return last + 1 if last < 20000 else None


def analyse(data, margin=0.05):
    inj = data["injection"]
    failures = inj["timeout"] + inj["exception"] + inj["incorrect"]
    visible = failures + inj["tcls"]
    p = failures / visible
    beams = dict(data["beams"])
    beams["both beams"] = {k: sum(b[k] for b in data["beams"].values())
                           for k in ("tcls", "crashes", "miscalculations")}
    needed = events_needed(failures, visible, margin)
    rows = []
    for name, b in beams.items():
        bad = b["crashes"] + b["miscalculations"]
        n = bad + b["tcls"]
        lo, hi = difference_interval(failures, visible, bad, n)
        row = {
            "beam": name, "tcls": b["tcls"], "failures": bad,
            "failure_share": bad / n, "failure_share_interval": wilson(bad, n),
            "difference_interval": (lo, hi),
            "failures_predicted_from_tcls": b["tcls"] * failures / inj["tcls"],
            "p_value": two_sided(bad, n, p),
            "result": classify(lo, hi, margin),
        }
        if "fluence_per_cm2" in b:
            f = b["fluence_per_cm2"]
            row["cross_sections_cm2"] = {k: cross_section(b[k], f) for k in ("sram_errors", "tcls", "crashes")}
            scale = inj["tcls"] / inj["injected"] * data["flip_flops"]
            row["flip_flop_cross_section_cm2"] = [x / scale for x in cross_section(b["tcls"], f)]
            row["sram_bit_cross_section_cm2"] = [x / data["sram_bits"] for x in cross_section(b["sram_errors"], f)]
            row["fluence_needed_per_cm2"] = needed and needed * f / n
        rows.append(row)
    return {
        "schema": "fpga-fi-trikarenos/v1",
        "source": data["source"],
        "data_origin": {"injection": inj["data_origin"], "beam": "beam_test"},
        "margin": margin, "confidence": 0.95,
        "injection": {"failures": failures, "tcls": inj["tcls"], "failure_share": p,
                      "failure_share_interval": wilson(failures, visible)},
        "events_needed": needed,
        "beams": rows,
    }


def _pct(x):
    return f"{100 * x:.1f}%"


def _range(x):
    return f"{100 * x[0]:.1f} to {100 * x[1]:.1f}%"


def _sci(x):
    return f"{x[0]:.2e} ({x[1]:.2e} to {x[2]:.2e})"


def markdown(r):
    i = r["injection"]
    out = ["# Trikarenos: injection compared with beam tests", "",
           f"Data published by the chip's authors: {r['source']['url']}", "",
           f"Injection predicts that {_pct(i['failure_share'])} ({_range(i['failure_share_interval'])}) of the visible "
           f"events are failures: {i['failures']} failures, {i['tcls']} lockstep corrections.", "",
           "| Beam | Corrections | Failures | Failures predicted | Share of failures | Difference interval | p-value | Result |",
           "|---|---|---|---|---|---|---|---|"]
    for b in r["beams"]:
        out.append(f"| {b['beam']} | {b['tcls']} | {b['failures']} | {b['failures_predicted_from_tcls']:.2f} "
                   f"| {_pct(b['failure_share'])} ({_range(b['failure_share_interval'])}) "
                   f"| {_range(b['difference_interval'])} | {b['p_value']:.2f} | {b['result']} |")
    out += ["", f"Margin {_pct(r['margin'])}, confidence 95%. About {r['events_needed']} visible events are needed "
            "to show equivalence, if the prediction is right.", "",
            "| Beam | Failure cross-section (cm²) | Per flip-flop (cm²) | Per SRAM bit (cm²) | Fluence needed (per cm²) |",
            "|---|---|---|---|---|"]
    for b in r["beams"]:
        if "cross_sections_cm2" in b:
            out.append(f"| {b['beam']} | {_sci(b['cross_sections_cm2']['crashes'])} | {_sci(b['flip_flop_cross_section_cm2'])} "
                       f"| {_sci(b['sram_bit_cross_section_cm2'])} | {b['fluence_needed_per_cm2']:.1e} |")
    return "\n".join(out + ["", "Intervals cover counting statistics only. This report is not certification evidence.", ""])


def main():
    ap = argparse.ArgumentParser(description="Trikarenos: published injection against published beam tests")
    ap.add_argument("--margin", type=float, default=0.05)
    ap.add_argument("--output", type=Path, default=Path("results"))
    a = ap.parse_args()
    r = analyse(load(), a.margin)
    a.output.mkdir(parents=True, exist_ok=True)
    (a.output / "trikarenos.json").write_text(json.dumps(r, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (a.output / "trikarenos.md").write_text(markdown(r), encoding="utf-8")
    print(markdown(r))


if __name__ == "__main__":
    main()
