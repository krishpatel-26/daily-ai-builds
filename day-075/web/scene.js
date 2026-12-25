'use strict';
const palette = ['#63dcfc', '#f7b36e', '#bf9dff', '#fb809f'];
function surface(canvas) {
  const w = canvas.clientWidth,
    h = canvas.clientHeight,
    d = Math.min(2, Math.max(1.5, window.devicePixelRatio || 1));
  if (canvas.width !== Math.round(w * d) || canvas.height !== Math.round(h * d)) {
    canvas.width = Math.round(w * d);
    canvas.height = Math.round(h * d);
  }
  const c = canvas.getContext('2d');
  c.setTransform(d, 0, 0, d, 0, 0);
  c.clearRect(0, 0, w, h);
  return { c, w, h, d };
}
function projection(w, h, map, flat) {
  const a = flat ? 0 : 0.4,
    co = Math.cos(a),
    si = Math.sin(a);
  const slope = flat ? 1 : w < 570 ? 0.64 : 0.52,
    z = flat ? 0 : 0.89;
  const bw = map.w * co + map.h * si,
    bh = (map.h * co + map.w * si) * slope;
  const s = Math.min((w - (w < 600 ? 24 : 56)) / (bw + 0.45), (h - (w < 600 ? 64 : 61)) / (bh + 1.04));
  function P(x, y, height = 0) {
    x -= map.w / 2;
    y -= map.h / 2;
    return [w / 2 + s * (x * co - y * si), h / 2 + s * ((x * si + y * co) * slope - height * z + 0.33)];
  }
  return { P, s, slope, co, si };
}
function paint(c, P) {
  c.lineJoin = 'round';
  c.lineCap = 'round';
  function poly(points, color, stroke, width = 1) {
    c.beginPath();
    for (let i = 0; i < points.length; i++) c[i ? 'lineTo' : 'moveTo'](...P(...points[i]));
    if (color) {
      c.closePath();
      c.fillStyle = color;
      c.fill();
    }
    if (stroke) {
      c.strokeStyle = stroke;
      c.lineWidth = width;
      c.stroke();
    }
  }
  function rect(x, y, z, w, d, col, edge, width) {
    poly(
      [
        [x, y, z],
        [x + w, y, z],
        [x + w, y + d, z],
        [x, y + d, z],
      ],
      col,
      edge,
      width
    );
  }
  function box(x, y, z, w, d, h, top, east, south) {
    poly(
      [
        [x + w, y, z],
        [x + w, y + d, z],
        [x + w, y + d, z + h],
        [x + w, y, z + h],
      ],
      east
    );
    poly(
      [
        [x, y + d, z],
        [x + w, y + d, z],
        [x + w, y + d, z + h],
        [x, y + d, z + h],
      ],
      south
    );
    rect(x, y, z + h, w, d, top);
  }
  return { poly, rect, box };
}
function warehouse(c, map, proj, flat) {
  const { P, s } = proj,
    { poly, rect, box } = paint(c, P),
    { w, h, rows } = map;
  c.save();
  c.shadowBlur = s * 0.83;
  c.shadowOffsetY = s * 0.5;
  c.shadowColor = '#050909cf';
  rect(0, 0, -0.34, w, h, '#111d26');
  c.restore();
  box(-0.08, -0.08, -0.38, w + 0.16, h + 0.16, 0.38, '#31404c', '#263342', '#354753');
  rect(0, 0, 0.005, w, h, '#253341');
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++) {
      rect(x + 0.018, y + 0.018, 0.012, 0.965, 0.965, (x * 7 + y * 3) % 11 < 3 ? '#2d3e4c' : '#2b3c4a');
      if (x % 3 === 0 && y % 3 === 0) rect(x - 0.033, y - 0.033, 0.013, 0.066, 0.066, '#91a8b5');
    }
  for (let y = 1; y < h - 1; y++)
    for (let x = 1; x < w - 1; x++) {
      if (rows[y][x] === '#') {
        rect(x - 0.1, y + 0.12, 0.02, 1.29, 1.22, '#1018248c');
        if (rows[y][x - 1] !== '#') rect(x - 0.13, y + 0.08, 0.02, 0.05, 0.83, '#b8a476');
        if (rows[y][x + 1] !== '#') rect(x + 1.08, y + 0.08, 0.02, 0.05, 0.83, '#b8a476');
      }
    }
  const crates = [
    ['#b38357', '#775038', '#95603d'],
    ['#d7ad75', '#806446', '#ac8054'],
    ['#6094af', '#34566d', '#45748e'],
    ['#89aec4', '#4a677d', '#5e839d'],
    ['#ae7954', '#715039', '#915f3c'],
  ];
  const wall = (x, y) => x === 0 || y === 0 || x === w - 1 || y === h - 1;
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++) {
      if (rows[y][x] !== '#') continue;
      if (wall(x, y)) {
        const high = y === 0 || x === 0 ? 0.54 : 0.23;
        box(x, y, 0, 1.005, 1.005, high, '#536776', '#354653', '#425563');
        rect(x + 0.022, y + 0.022, high + 0.005, 0.955, 0.955, '#718695');
        if ((x + y) % 4 === 1) rect(x + 0.19, y + 0.44, high + 0.01, 0.62, 0.12, '#c3d2d6');
        continue;
      }
      const group = (x * 19 + y * 37 + x * y) % 17;
      const level = (x * 47 + y * 5) % 5 === 0 ? 0.79 : 1.42;
      box(x + 0.02, y + 0.016, 0, 0.96, 0.97, 0.11, '#435965', '#172229', '#20323c');
      for (let j = 0; j < (level > 1 ? 2 : 1); j++) {
        const z = 0.11 + j * 0.63;
        const cc = crates[(group + j * 2) % crates.length];
        box(x + 0.1, y + 0.09, z, 0.8, 0.82, 0.52, ...cc);
        if (j === 1 || level < 1) {
          rect(x + 0.43, y + 0.09, z + 0.523, 0.12, 0.82, '#ffffff37');
          rect(x + 0.18, y + 0.23, z + 0.525, 0.16, 0.27, '#e7e5d8');
        }
        box(x + 0.024, y + 0.018, z + 0.53, 0.952, 0.964, 0.095, '#738b97', '#ab6b34', '#ce8843');
      }
      if (!flat) {
        for (const [u, v] of [
          [0.9, 0.03],
          [0.9, 0.9],
          [0.03, 0.9],
        ])
          box(x + u, y + v, 0.1, 0.078, 0.078, level - 0.09, '#b8c7cd', '#657e8d', '#9aafbb');
      }
      const top = level > 1 ? 1.38 : 0.75;
      const cap = crates[(group + 2) % crates.length][0];
      rect(x + 0.08, y + 0.06, top + 0.01, 0.84, 0.87, cap);
      rect(x + 0.435, y + 0.06, top + 0.02, 0.12, 0.87, '#fff5cf48');
      rect(x + 0.19, y + 0.21, top + 0.025, 0.15, 0.22, '#f4e9d7b3');
      rect(x + 0.04, y + 0.02, top + 0.03, 0.92, 0.045, '#b7c5cd');
    }
  if (!flat) {
    for (let j = 1; j < w - 2; j += 4)
      poly(
        [
          [j, h, -0.19],
          [j + 1.3, h, -0.19],
        ],
        null,
        '#6d8190',
        1.5
      );
  }
}
function robot(c, proj, x, y, col, t) {
  const { P, s, slope } = proj,
    { box, rect } = paint(c, P);
  c.save();
  c.shadowBlur = 16;
  c.shadowColor = col;
  c.beginPath();
  c.ellipse(...P(x, y, 0.025), s * 0.73, s * 0.73 * slope, 0, 0, Math.PI * 2);
  c.fillStyle = col + '32';
  c.fill();
  c.strokeStyle = col;
  c.lineWidth = 1.65;
  c.stroke();
  c.restore();
  box(x - 0.45, y - 0.47, 0.04, 0.9, 0.94, 0.2, '#19232d', '#080d12', '#10171c');
  box(x - 0.45, y - 0.46, 0.22, 0.9, 0.92, 0.21, '#e5ecef', '#6b8597', '#91a8b8');
  rect(x - 0.45, y - 0.45, 0.44, 0.15, 0.9, col);
  rect(x + 0.3, y - 0.45, 0.44, 0.15, 0.9, col);
  rect(x - 0.28, y - 0.39, 0.46, 0.56, 0.75, '#343c45');
  const center = P(x, y, 0.63);
  c.fillStyle = '#10191d';
  c.beginPath();
  c.ellipse(...center, s * 0.25, s * 0.25 * slope, 0, 0, Math.PI * 2);
  c.fill();
  c.fillStyle = col;
  c.beginPath();
  c.ellipse(...center, s * 0.16, s * 0.16 * slope, 0, 0, Math.PI * 2);
  c.fill();
  c.beginPath();
  c.ellipse(...P(x, y, 0.02), s * 0.91, s * 0.91 * slope, 0, t, t + 1.48);
  c.strokeStyle = col;
  c.lineWidth = 2;
  c.stroke();
}
function renderer(canvas) {
  const cache = document.createElement('canvas');
  let savedMap,
    key = '';
  return (map, r, truth, flat, time, offset) => {
    const { w, h, c, d } = surface(canvas);
    if (!w || !h) return;
    const proj = projection(w, h, map, flat),
      { P, s, slope } = proj;
    const hash = [w, h, d, flat].join('/');
    if (map !== savedMap || hash !== key) {
      cache.width = canvas.width;
      cache.height = canvas.height;
      const base = cache.getContext('2d');
      base.scale(d, d);
      warehouse(base, map, proj, flat);
      key = hash;
      savedMap = map;
    }
    c.drawImage(cache, 0, 0, w, h);
    const { poly } = paint(c, P);
    const dirs = [
      [0, -1],
      [1, -1],
      [1, 0],
      [1, 1],
      [0, 1],
      [-1, 1],
      [-1, 0],
      [-1, -1],
    ];
    map.starts.forEach(({ x, y, label }, j) => {
      const color = palette[j],
        selected = truth === j;
      const ax = x + 0.5 + offset.x,
        ay = y + 0.5 + offset.y;
      const center = P(ax, ay, 0.2);
      const faded = r.max > 0.58 && r.guess !== j;
      c.save();
      c.globalAlpha = faded ? 0.4 : 1;
      const sig = r.signatures[j];
      for (let k = 0; k < 8; k++) {
        const [u, v] = dirs[k],
          t = sig[k] + (sig[k] === 4 ? 0 : 0.44);
        const to = [ax + u * t, ay + v * t, 0.2];
        poly([[ax, ay, 0.2], to], null, '#60daf8a8', s > 22 ? 1.25 : 0.85);
        c.beginPath();
        c.arc(...P(...to), Math.max(1.2, s * 0.061), 0, Math.PI * 2);
        c.fillStyle = '#88e8fc';
        c.fill();
      }
      const pts = [[ax, ay, 0.24]];
      if (r.target?.path.length) {
        let cx = ax,
          cy = ay;
        for (const [dx, dy] of r.target.path) {
          cx += dx;
          cy += dy;
          pts.push([cx, cy, 0.24]);
        }
        c.setLineDash([s * 0.13, s * 0.15]);
        poly(pts, null, '#c0f783', Math.max(1.6, s * 0.093));
        c.setLineDash([]);
        c.beginPath();
        c.ellipse(...P(cx, cy, 0.23), s * 0.21, s * 0.21 * slope, 0, 0, Math.PI * 2);
        c.strokeStyle = '#c0f783';
        c.lineWidth = 1.7;
        c.stroke();
      }
      robot(c, proj, ax, ay, color, time);
      const font = w < 470 ? 10 : 12,
        bw = selected ? 66 : font + 11,
        bh = font + 9;
      const by = center[1] - s * 0.72 - bh - 6,
        bx = center[0] - bw / 2;
      c.beginPath();
      c.moveTo(center[0], by + bh);
      c.lineTo(center[0], center[1] - s * 0.42);
      c.strokeStyle = color;
      c.lineWidth = 1.2;
      c.stroke();
      c.beginPath();
      c.roundRect(bx, by, bw, bh, 6);
      c.fillStyle = color;
      c.fill();
      c.fillStyle = '#101b25';
      c.textAlign = 'center';
      c.font = 'bold ' + font + 'px Arial';
      c.fillText(label + (selected ? ' · TRUE' : ''), center[0], by + bh / 2 + font * 0.34);
      c.restore();
    });
  };
}
module.exports = { renderer, surface, palette };
