# Day 076 · CoatLab

PassPlan simulates a robot coating a flat surface. PatchIQ plans a bounded correction using the first coat measurements.

Run with Node 20+ from day-076. No npm dependencies.

```sh
node build.js
node --test tests/*.test.js
node benchmark.js
node cli.js analyze examples/patch.csv
```

Open dist/CoatLab.html in a browser. Play the sweeps, open PatchIQ and compare Input, Uniform and Optimized. Try Heavy centre pass to see a limit of additive correction. Load examples/patch.csv to test measurement import.

The default synthetic example reaches 43.75% within the chosen band initially, 9.375% under uniform correction and 90.625% under optimized correction at the same summed second-coat input. No hardware has been tested. Never apply these dimensionless outputs as robot instructions.

[Simulation](docs/simulation.md) · [Optimization](docs/optimization.md) · [CSV format](docs/data.md) · [Results](docs/results.json)
