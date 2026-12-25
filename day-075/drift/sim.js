'use strict';
const { stream } = require('../core/random');
const labels = ['Nominal', 'Wheel slip', 'Gyro bias', 'LiDAR freeze'];
const modes = ['clean', 'slip', 'gyro', 'freeze', 'compound', 'idle'];
// Signed, body-frame increments. The labels and ideal motion never enter inference.
function simulate(mode = 'slip', seed = 15, shift = false) {
  if (!modes.includes(mode)) throw Error('Unknown sensor scenario.');
  const r = stream(seed),
    phase = r() * 6.28,
    pace = 0.18 + r() * 0.66;
  const slip = (shift ? 0.045 : 0.13) + r() * (shift ? 0.21 : 0.44);
  const bias = (r() > 0.5 ? 1 : -1) * ((shift ? 0.014 : 0.04) + r() * (shift ? 0.05 : 0.135));
  const factor = (shift ? 1.7 : 0.72) + r() * 0.62;
  const scale = (r() - 0.5) * (shift ? 0.11 : 0.038);
  const gyroZero = (r() - 0.5) * 0.017;
  const start = 55 + r.int(30),
    end = 175 + r.int(25);
  const data = [];
  for (let i = 0; i < 260; i++) {
    const t = i / 10,
      on = i >= start && i < end;
    const v =
      mode === 'idle'
        ? 0
        : pace * (1 + 0.18 * Math.sin(t * 0.63 + phase)) * (i > 218 && i < 245 ? 0.02 : 1);
    const yaw = mode === 'idle' ? 0 : 0.32 * Math.cos(t * 0.45 + phase) + 0.095 * Math.sin(t * 1.2 + phase);
    const spinning = on && (mode === 'slip' || mode === 'compound');
    const drifting = on && (mode === 'gyro' || mode === 'compound');
    const frozen = on && mode === 'freeze' && (!shift || i % 7 !== 0);
    const noise = (s) => s * r.normal() * factor;
    data.push({
      time_s: (i + 1) / 10,
      wheel_m: 0.1 * (v * (1 + scale + (spinning ? slip : 0)) + noise(0.014)),
      scan_m: frozen ? 0 : 0.1 * (v + noise(0.024)),
      wheel_rad: 0.1 * (yaw + noise(0.012) + (spinning ? 0.018 : 0)),
      imu_rad: 0.1 * (yaw + gyroZero + noise(0.011) + (drifting ? bias : 0)),
      scan_rad: frozen ? 0 : 0.1 * (yaw + noise(0.019)),
    });
  }
  return { data, start, end, mode };
}
module.exports = { simulate, labels, modes };
