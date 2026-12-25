'use strict';
const size = 20;
const names = [
  'Travel mismatch',
  'Travel RMS',
  'Yaw mismatch',
  'Yaw RMS',
  'Gyro vs scan',
  'Gyro vs scan RMS',
  'Wheel vs scan yaw',
  'Wheel vs scan yaw RMS',
  'Silent scan share',
  'Wheel activity',
  'Scan activity',
  'Travel ratio',
];
function features(data, end) {
  if (!Number.isInteger(end) || end < size - 1 || end >= data.length) throw Error('Need 20 samples.');
  const v = Array(11).fill(0);
  for (let i = end - size + 1; i <= end; i++) {
    const a = data[i];
    const diffs = [
      a.wheel_m - a.scan_m,
      a.imu_rad - a.wheel_rad,
      a.imu_rad - a.scan_rad,
      a.wheel_rad - a.scan_rad,
    ];
    for (let k = 0; k < 4; k++) {
      const d = diffs[k] * 10;
      v[2 * k] += d;
      v[2 * k + 1] += d * d;
    }
    v[8] += Number(Math.abs(a.scan_m) < 1e-7 && Math.abs(a.scan_rad) < 1e-7);
    v[9] += Math.abs(a.wheel_m) * 10;
    v[10] += Math.abs(a.scan_m) * 10;
  }
  const x = v.map((s, i) => (i < 8 && i % 2 ? Math.sqrt(s / size) : Math.abs(s / size)));
  x.push(x[0] / Math.max(0.05, x[9], x[10]));
  return x;
}
module.exports = { size, names, features };
