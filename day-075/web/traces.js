'use strict';
const { surface } = require('./scene');
const { intervals } = require('../drift/analyze');
const { labels } = require('../drift/sim');
const colors = ['#bfee84', '#ffb176', '#c5a1ff', '#76dfff', '#788698'];
function geometry(w) {
  return { left: 46, width: w - 67 };
}
function indexAt(canvas, clientX, n) {
  const { left, width } = geometry(canvas.clientWidth);
  return Math.max(
    19,
    Math.min(n - 1, Math.round(((clientX - canvas.getBoundingClientRect().left - left) / width) * (n - 1)))
  );
}
function draw(canvas, data, steps, index) {
  const { w, h, c } = surface(canvas);
  if (!w) return;
  const { left, width } = geometry(w),
    x = (i) => left + (width * i) / (data.length - 1);
  const size = (h - 78) / 2,
    small = w < 510;
  function text(value, pos, y, color, align = 'left', font = '11px monospace') {
    c.font = font;
    c.fillStyle = color;
    c.textAlign = align;
    c.fillText(value, pos, y);
  }
  const signals = [
    [
      ['wheel_m', 'Wheel', '#f6b66e'],
      ['scan_m', 'LiDAR', '#66d8ff'],
    ],
    [
      ['wheel_rad', 'Wheel', '#f6b66e'],
      ['scan_rad', 'LiDAR', '#66d8ff'],
      ['imu_rad', 'IMU', '#c3a0ff'],
    ],
  ];
  signals.forEach((series, i) => {
    const top = size * i + 35,
      bot = top + size - 54;
    const amp = Math.max(
      0.1,
      ...series.map(([k]) => data.reduce((m, a) => Math.max(m, 10 * Math.abs(a[k])), 0))
    );
    const low = i
      ? -amp * 1.12
      : Math.min(0, ...series.map(([k]) => data.reduce((m, a) => Math.min(m, 10 * a[k]), 0))) - amp * 0.1;
    const high = amp * 1.12,
      y = (v) => top + ((bot - top) * (high - v)) / (high - low);
    text(
      i
        ? small
          ? 'Yaw · rad/s'
          : 'Yaw rate   /   rad/s'
        : small
          ? 'Speed · m/s'
          : 'Travel speed   /   m/s',
      17,
      top - 14,
      '#e3eaf3',
      'left',
      (small ? '12' : '13') + 'px Arial'
    );
    series.forEach(([, name, col], j) => {
      const xp = w - 18 - (series.length - j) * (small ? 51 : 68);
      c.fillStyle = col;
      c.fillRect(xp, top - 20, 10, 2);
      text(name, xp + 14, top - 15, col, 'left', '11px Arial');
    });
    for (let k = 0; k <= 4; k++) {
      const py = top + (k * (bot - top)) / 4;
      c.fillStyle = '#2b333e';
      c.fillRect(left, py, width, 1);
      text(
        (high - (k * (high - low)) / 4).toFixed(2),
        left - 6,
        py + 4,
        '#8c9bac',
        'right',
        '10px monospace'
      );
    }
    c.fillStyle = '#c0f78312';
    c.fillRect(x(index - 19), top, x(index) - x(index - 19), bot - top);
    for (const [key, , col] of series) {
      c.beginPath();
      c.strokeStyle = col;
      c.lineWidth = small ? 1.25 : 1.7;
      c.lineJoin = 'round';
      const skip = Math.max(1, Math.floor(data.length / width));
      // Preserve min and max within each pixel bucket on long logs.
      for (let k = 0; k < data.length; k += skip) {
        let hi = k,
          lo = k;
        for (let j = k + 1; j < k + skip && j < data.length; j++) {
          if (data[j][key] > data[hi][key]) hi = j;
          if (data[j][key] < data[lo][key]) lo = j;
        }
        for (const j of hi === lo ? [hi] : hi < lo ? [hi, lo] : [lo, hi])
          c.lineTo(x(j), y(10 * data[j][key]));
      }
      c.stroke();
      c.fillStyle = col;
      c.beginPath();
      c.arc(x(index), y(10 * data[index][key]), 3.6, 0, Math.PI * 2);
      c.fill();
    }
  });
  const base = h - 59;
  text('Predicted state', 17, base - 9, '#ebf1f7', 'left', '12px Arial');
  text(steps[index - 19].label, w - 20, base - 9, '#c0f783', 'right', '12px Arial');
  c.fillStyle = '#303946';
  c.fillRect(left, base, width, 10);
  for (const block of intervals(steps)) {
    const id = labels.indexOf(block.label);
    c.fillStyle = colors[id < 0 ? 4 : id];
    c.fillRect(
      x(block.first),
      base,
      Math.max(1, x(Math.min(data.length - 1, block.last + 1)) - x(block.first)),
      10
    );
  }
  const ticks = small ? 4 : 8;
  for (let j = 0; j <= ticks; j++) {
    const k = Math.round(((data.length - 1) * j) / ticks);
    text(
      (data[k].time_s - data[0].time_s).toFixed(1) + 's',
      x(k),
      base + 31,
      '#9aaabc',
      'center',
      '10px monospace'
    );
  }
  c.fillStyle = '#c0f783';
  c.fillRect(x(index), 33, 1, base - 21);
}
module.exports = { draw, indexAt, colors };
