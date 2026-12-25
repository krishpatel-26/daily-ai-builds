# Day 075 · Vector Robotics Lab

**What should a robot do when three aisles look the same? What if its sensors disagree about where it moved?**

Two offline experiments explore these questions. EchoNav decides where to look next. DriftLens uses a trained ensemble to review motion logs. Both run in a single portable HTML file. The experiments are separate. DriftLens does not control EchoNav or any physical robot.

## Start

If you downloaded the release, open **dist/VectorLab.html** in a desktop browser. For a source checkout, run the following in day-075 with Node 20 or newer. There is no npm installation step.

```sh
node build.js
node --test tests/*.test.js
node benchmark.js
```

Open **dist/VectorLab.html**. Building trains the forest from seeded synthetic trajectories and embeds the trees, code and styling. All browser operations are local.

## EchoNav

1. Start with **Twin racks**. A, B and C represent possible starts for one robot. The three estimates are equally likely.
2. Choose **Run search**. Watch the predicted beams and route change. Drag the playback control to inspect each actual simulated observation. Select **Reveal start** to compare the answer with ground truth.
3. Switch to **Random walk** for comparison. Choose **Perfect symmetry** to see an unresolved case. Use **Benchmarks** for 300 paired trials on the current settings.
4. Use **Edit map** to draw a new environment or paste [the sample](examples/racks.txt). Use the download icon for a JSON run containing the map, observations, candidate weights, decisions and true start.

The renderer shows a raised view of a planar grid. The model assumes a known map, fixed orientation, exact moves and two to four possible starts. It is a localization experiment, with no live navigation or obstacle avoidance interface.

## DriftLens

Choose **Wheel slip**, **Gyro bias** or **LiDAR freeze**. Drag the plot or play the trace to move the two-second window. Try **Mixed faults** or **Stationary** to see a review decision. The colored strip shows how the diagnosis changes. Select **Benchmarks** to compare ordinary and shifted conditions.

Load [gyro.csv](examples/gyro.csv) or use your own six-column numeric CSV. Provide 20 to 20,000 aligned samples, 10 Hz with up to 5 ms timestamp jitter per step. Each row contains **increments** over one interval. The travel fields are signed forward metres. Rotation is signed yaw change in radians, counterclockwise positive. Do not provide cumulative poses, raw range beams, rates or degrees. Keep the file under 4 MB.

```csv
time_s,wheel_m,scan_m,wheel_rad,imu_rad,scan_rad
0.1,0.041,0.039,0.004,0.005,0.004
0.2,0.043,0.041,0.006,0.007,0.006
```

The snippet illustrates the format. Use the complete sample for testing. The [ROS 2 adapter](ros/README.md) converts existing wheel odometry, scan-matching odometry and IMU messages. It is optional and read-only.

## Command line

```sh
node cli.js locate examples/racks.txt active 1 42 > search.json
node cli.js sample freeze > freeze.csv
node cli.js diagnose freeze.csv > report.json
```

Use active or random, followed by a zero-based true start and a seed. The classifier report includes each window, the leading class, any review reason and contiguous intervals. The test suite also includes optional [browser checks](tests/browser.py) using Python Playwright and Chromium. Set CHROME_PATH to an installed browser executable if necessary.

## Evidence and limits

EchoNav resolved 300/300 Twin racks trials correctly versus 198/300 for the random walk. Active search also made one wrong lock at the freight depot and left all 300 symmetric cases unresolved. DriftLens correctly classified 397/400 reference runs and 257/400 shifted runs, with 128 shifted cases sent for review. These counts come entirely from simulation. No real robot was evaluated or controlled.

[Methods and failure cases](docs/experiments.md) · [Reproducible results](docs/results.json)
