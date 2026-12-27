# fpga-fi-correlation

Golden-Run Correlation Engine: compares fault injection results with radiation test results.

> **Status: simulation prototype. All published results are simulated data.**
> Detection rates are preset parameters of the simulator, not measurements on FPGA hardware. The figures must not be used as safety evidence, and no ISO 26262, DO-254 or IEC 61508 compliance is claimed.

Both files in `sample_data/` are synthetic, including the "radiation" file: no beam test was performed to obtain those values. Any correlation or certification verdict computed from them only demonstrates the software.

## Usage

```bash
make install     # install dependencies
make correlate   # run the correlation on the simulated sample data
make test        # run the tests
make dashboard   # local dashboard on port 8081
```
