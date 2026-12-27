# Trikarenos: published injection against published beam tests

Trikarenos is a fault-tolerant RISC-V chip made in 28 nm technology. Its authors published both a fault injection campaign and beam tests with neutrons and protons. This page checks whether the two agree.

> **The measurements are not ours.** Every count is transcribed from M. Rogenmoser et al., [*Trikarenos: Design and Experimental Characterization of a Fault-Tolerant 28nm RISC-V-based SoC*](https://arxiv.org/abs/2407.05938v2), accepted in IEEE Transactions on Nuclear Science. The comparison is ours and has not been reviewed by the authors. It is not certification evidence.

## Result

**The beam data are compatible with the injection, but far too few to confirm it.**

| Beam | Lockstep corrections | Failures seen | Failures predicted | Share of failures, 95% interval | Result |
|---|---|---|---|---|---|
| Neutrons | 13 | 0 | 0.96 | 0 to 22.8% | `INCONCLUSIVE` |
| Protons, 200 MeV | 11 | 1 | 0.81 | 1.5 to 35.4% | `INCONCLUSIVE` |
| Both | 24 | 1 | 1.77 | 0.7 to 19.5% | `INCONCLUSIVE` |

The injection predicts a share of 6.9% (6.4 to 7.3%). Showing agreement within 5 percentage points would take about 172 visible events instead of 13 and 12. That is roughly 13 times the neutron fluence or 14 times the proton fluence used.

## Method

A beam test does not count the bits flipped in flip-flops, so failures per flipped bit cannot be measured. It does count two visible effects:

- corrections by the triple-core lockstep (TCLS);
- failures: crashes and wrong results.

The share of failures among these events needs neither the fluence nor the number of flipped bits, and the injection predicts it: 904 failures and 12,283 corrections in 100,000 injections. Differences use the same Newcombe intervals as the rest of this repository.

## Cross-sections

Counts divided by fluence, with exact 95% Poisson intervals, in cm²:

| Beam | Failures | Per flip-flop | Per SRAM bit |
|---|---|---|---|
| Neutrons | below 5.36e-12 | 7.4e-15 (3.9e-15 to 1.3e-14) | 1.07e-14 |
| Protons | 3.4e-13 (8.7e-15 to 1.9e-12) | 1.5e-15 (0.7e-15 to 2.6e-15) | 1.11e-15 |

Our upper bounds match the six in the article's tables II and III within 0.5%. The article's central values for lockstep corrections, and so for flip-flops (9.9e-15 and 2.04e-15), are higher than counts divided by fluence. They lie inside our intervals.

## Limits

- Injection flips only flip-flops. A beam also disturbs logic gates and memory.
- The model assumes that all flip-flops are equally sensitive.
- The program under the beam was not identical in all tests. The article says a part was added for the proton runs.
- The article links the one crash to the debug module, which its injections also identify as vulnerable. One event proves nothing more.
- Intervals cover counting only, not dosimetry.

## Run it

```bash
make trikarenos   # writes results/trikarenos.json and .md
make test         # also checks the transcription against the article
```

All transcribed numbers are in [data.json](data.json), with their table numbers.
