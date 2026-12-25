'use strict';
const { $, button, range, bars, modal, save, toast } = require('./ui');
const { draw, indexAt, colors } = require('./traces');
const { labels, simulate } = require('../drift/sim');
const { parseCSV, csv } = require('../drift/io');
const { analyze, intervals } = require('../drift/analyze');

function setup(forest) {
  let data,
    steps,
    index,
    timer,
    seed = 15,
    source = 'simulation',
    file = '';
  const canvas = $('traces');
  function stop() {
    clearInterval(timer);
    timer = null;
  }
  function paint() {
    if (!$('drift').hidden) draw(canvas, data, steps, index);
  }
  function render() {
    const d = steps[index - 19],
      x = d.x;
    const end = index === data.length - 1;
    if (end) stop();
    $('source').innerHTML =
      '<span class="dot"></span>' + (source === 'simulation' ? 'Synthetic trace' : 'Imported CSV');
    $('clock').textContent = 'T + ' + (data[index].time_s - data[0].time_s).toFixed(1) + ' s';
    $('length').textContent = data.length + ' samples';
    $('filename').textContent = file;
    $('flag').textContent = d.reason ? 'Review' : d.leader ? 'Flagged' : 'Stable';
    $('flag').className = 'pill' + (d.reason || d.leader ? '' : ' ok');
    $('fault').textContent = d.label;
    $('reason').textContent =
      d.reason ||
      [
        'The three motion estimates broadly agree in this window.',
        'Wheel travel differs from scan displacement. Check for slip or a scale error.',
        'IMU rotation disagrees with the wheel and scan estimates. Check gyro offset.',
        'Repeated zero scan motion during wheel activity. Check scan timestamps.',
      ][d.leader];
    bars('votes', labels, d.votes, colors);
    const metric = (name, value) => '<div><span>' + name + '</span><b>' + value + '</b></div>';
    $('numbers').innerHTML =
      metric('Travel error · RMS', x[1].toFixed(3) + ' m/s') +
      metric('Gyro vs wheel · RMS', x[3].toFixed(3) + ' rad/s') +
      metric('Silent scan pairs', Math.round(x[8] * 100) + '%') +
      metric('Samples', index - 18 + '–' + (index + 1));
    button(
      'watch',
      timer ? 'pause' : end ? 'reset' : 'play',
      timer ? 'Pause' : end ? 'Replay' : 'Play trace'
    );
    $('watch').disabled = steps.length === 1;
    $('cursor').disabled = steps.length === 1;
    range('cursor', index, data.length - 1);
    paint();
  }
  function load(rows, name, kind) {
    stop();
    data = rows;
    file = name;
    source = kind;
    steps = analyze(forest, data);
    index = kind === 'simulation' ? 129 : Math.floor((19 + data.length - 1) / 2);
    $('resample').disabled = kind !== 'simulation';
    render();
  }
  function example() {
    const m = $('signal').value;
    load(
      simulate(m, seed).data,
      'Simulation ' + seed + ' · ' + $('signal').selectedOptions[0].textContent,
      'simulation'
    );
  }
  $('signal').onchange = example;
  $('resample').onclick = () => {
    seed++;
    example();
  };
  $('watch').onclick = () => {
    if (timer) stop();
    else {
      if (index === data.length - 1) index = 19;
      timer = setInterval(() => {
        index++;
        render();
      }, 100);
    }
    render();
  };
  $('rewind').onclick = () => {
    stop();
    index = 19;
    render();
  };
  $('cursor').oninput = (e) => {
    stop();
    index = +e.target.value;
    render();
  };
  const scrub = (e) => {
    stop();
    index = indexAt(canvas, e.clientX, data.length);
    render();
  };
  canvas.onpointerdown = (e) => {
    canvas.setPointerCapture(e.pointerId);
    scrub(e);
  };
  canvas.onpointermove = (e) => {
    if (canvas.hasPointerCapture(e.pointerId)) scrub(e);
  };
  $('raw').onclick = () => save('DriftLens-trace.csv', csv(data));
  $('exportDrift').onclick = () =>
    save('DriftLens-report.json', { source, version: 1, labels, blocks: intervals(steps), steps });
  $('format').onclick = () =>
    modal(
      'Motion trace format',
      '<p>Use numeric CSV, 20–20,000 samples, up to 4 MB. The six columns may be reordered.</p><code>time_s,wheel_m,scan_m,wheel_rad,imu_rad,scan_rad</code>' +
        '<p>Use aligned increments at 10 Hz. Travel is signed forward displacement in metres. Rotation is signed yaw change in radians, counterclockwise positive. Use scan-matched motion, rather than raw range readings.</p>' +
        '<p>Use Trace CSV to save an example. The model was trained entirely on simulation. Its scores measure tree agreement. Review real logs independently.</p>'
    );
  $('upload').onclick = () => $('uploader').click();
  $('uploader').onchange = async (e) => {
    const input = e.target,
      f = input.files[0];
    if (!f) return;
    try {
      if (f.size > 4000000) throw Error('Choose a CSV under 4 MB.');
      const rows = parseCSV(await f.text());
      load(rows, f.name, 'csv');
      $('signal').value = 'file';
      toast('Loaded ' + rows.length + ' aligned samples');
    } catch (error) {
      toast(error.message);
    } finally {
      input.value = '';
    }
  };
  example();
  return {
    pause() {
      stop();
      render();
    },
    draw: paint,
  };
}
module.exports = { setup };
