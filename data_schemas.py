"""Input checks. Every file must state where its data come from."""
ORIGINS = ("simulation", "hardware_injection", "beam_test", "synthetic_example")
FIELDS = {"injection": ("injected", "failures"),
          "beam": ("upsets", "failures", "fluence_per_cm2")}


def validate(data, kind):
    """Return {design: record} or raise ValueError."""
    if not isinstance(data, dict) or data.get("kind") != kind:
        raise ValueError(f"expected a file with kind '{kind}'")
    if data.get("data_origin") not in ORIGINS:
        raise ValueError(f"data_origin must be one of {ORIGINS}")
    total, failed = FIELDS[kind][:2]
    out = {}
    for rec in data.get("designs", []):
        name = rec.get("design")
        if not name or name in out:
            raise ValueError(f"missing or repeated design name: {name!r}")
        for f in FIELDS[kind]:
            if not isinstance(rec.get(f), (int, float)) or isinstance(rec[f], bool):
                raise ValueError(f"{name}: '{f}' must be a number")
        if not (isinstance(rec[total], int) and isinstance(rec[failed], int)
                and 0 <= rec[failed] <= rec[total] and rec[total] > 0):
            raise ValueError(f"{name}: need integers with 0 <= {failed} <= {total} and {total} > 0")
        if kind == "beam" and rec["fluence_per_cm2"] <= 0:
            raise ValueError(f"{name}: fluence must be positive")
        out[name] = rec
    if not out:
        raise ValueError("no designs in file")
    return out
