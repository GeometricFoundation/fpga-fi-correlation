"""Markdown report."""


def _pct(x):
    return f"{100 * x:.2f}%"


def _range(pair):
    return f"{100 * pair[0]:.2f} to {100 * pair[1]:.2f}%"


def markdown(r):
    out = ["# Fault injection compared with beam test", ""]
    if r["demonstration_only"]:
        out += ["> **Demonstration only.** At least one input is not real measurement data, "
                "so this report says nothing about any device.", ""]
    out += [f"Overall: **{r['overall']}** (margin {_pct(r['margin'])}, confidence {_pct(r['confidence'])})", "",
            f"Data origin: injection = {r['data_origin']['injection']}, beam = {r['data_origin']['beam']}", "",
            "| Design | Injection: failures per upset | Beam: failures per upset | Difference interval "
            "| Failure cross-section (cm²) | Result |", "|---|---|---|---|---|---|"]
    for d in r["designs"]:
        lo, hi = d["beam_failure_cross_section_interval"]
        out.append(f"| {d['design']} | {_pct(d['injection_failure_rate'])} ({_range(d['injection_interval'])}) "
                   f"| {_pct(d['beam_failure_rate'])} ({_range(d['beam_interval'])}) "
                   f"| {_range(d['difference_interval'])} "
                   f"| {d['beam_failure_cross_section_cm2']:.2e} ({lo:.2e} to {hi:.2e}) | {d['result']} |")
    if r["unmatched_designs"]:
        out += ["", "Not compared (present in one file only): " + ", ".join(r["unmatched_designs"])]
    out += ["", "Intervals cover counting statistics only, not dosimetry or test setup uncertainty. "
            "This report is not certification evidence.", ""]
    return "\n".join(out)
