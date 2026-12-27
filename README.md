# fpga-fi-correlation

Compares fault injection results with beam test results, design by design.

> **The files in `sample_data/` are invented examples**, including the beam file: no beam test was performed. Reports made from them are marked as demonstration only. This tool gives no certification verdict.

## Method

For each design present in both files, the tool compares the probability that one upset causes a failure.

| Result | Condition |
|---|---|
| `EQUIVALENT_WITHIN_MARGIN` | the whole interval of the difference lies inside the margin |
| `DIFFERENT` | the interval excludes zero but is not inside the margin |
| `INCONCLUSIVE` | anything else: more data are needed |

Differences use Newcombe intervals built on Wilson intervals; the failure cross-section uses an exact Poisson interval. Earlier versions used a correlation coefficient on six points, which cannot show agreement. The margin (0.05 by default) is a choice to justify for each project, before looking at the data.

Intervals cover counting statistics only. Dosimetry, flux, pile-up of upsets and differences between the injected and the irradiated memory are not included.

## Usage

Python 3.10 or later, no other package.

```bash
make test         # run the tests
make correlate    # compare the two example files
python3 correlation_engine.py --injection a.json --beam b.json --margin 0.02
```

Each input file needs `kind` (`injection` or `beam`), `data_origin` and `designs`; see `sample_data/`. Accepted origins are `simulation`, `hardware_injection`, `beam_test` and `synthetic_example`.

Simulator: [fpga-fi-docker](https://github.com/GeometricFoundation/fpga-fi-docker). Results page: [fpga-fi-dashboard](https://geometricfoundation.github.io/fpga-fi-dashboard/).
