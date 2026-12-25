'use strict';
const { $, init, toggle, modal } = require('./ui');
const echo = require('./echo'),
  drift = require('./drift');
const { labels } = require('../drift/sim');
const { evaluate } = require('../drift/evaluate');
function main(forest) {
  init();
  const a = echo.setup(),
    b = drift.setup(forest);
  function pause() {
    a.pause();
    b.pause();
  }
  function tab(isEcho) {
    pause();
    $('echo').hidden = !isEcho;
    $('drift').hidden = isEcho;
    toggle('navEcho', isEcho, 'active');
    toggle('navDrift', !isEcho, 'active');
    (isEcho ? a : b).draw();
  }
  $('navEcho').onclick = () => tab(true);
  $('navDrift').onclick = () => tab(false);
  addEventListener('resize', () => {
    a.draw();
    b.draw();
  });
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) pause();
  });
  $('help').onclick = () => {
    pause();
    modal(
      'Field guide',
      '<h3>EchoNav · Find the starting aisle</h3><p>The markers represent possible locations of a single robot. The robot knows its orientation and how far it moved. Only the simulator knows the true start. Use <strong>Run search</strong> or step through each scan.</p>' +
        '<p>The map shows predicted range beams for each candidate. The eight bars show the noisy observation. One lit segment means zero clear cells. Five means at least four. An empty bar indicates a dropped beam.</p>' +
        '<p>Active search looks up to eight steps ahead for a useful scan, then replans after each move. The robot only considers cells open for every possible start. A lock requires at least 98.5% posterior mass. Try Perfect symmetry to see when the robot cannot tell.</p>' +
        '<h3>DriftLens · Check a motion log</h3><p>Drag either chart to inspect the preceding 20 samples. A 31-tree forest scores four motion patterns. Grey timeline segments indicate review or warm-up. The scores show model agreement. They are uncalibrated.</p>' +
        '<p>Both experiments use synthetic data. There is no device connection. All computations stay in this tab. Exports include the complete run, even when playback is paused.</p>'
    );
  };
  $('bench').onclick = () => {
    pause();
    const table = (head, rows) =>
      '<table><thead><tr>' +
      head.map((x) => '<th>' + x + '</th>').join('') +
      '</tr></thead><tbody>' +
      rows.map((r) => '<tr>' + r.map((x) => '<td>' + x + '</td>').join('') + '</tr>').join('') +
      '</tbody></table>';
    if (!$('echo').hidden) {
      const results = a.compare();
      modal(
        'Localization benchmark',
        '<p>300 paired trials per policy on the selected map with your current beam error and dropout. Both use the same starts and noise draws.</p>' +
          table(
            ['Policy', 'Right', 'Wrong', 'Open', 'Scans'],
            results.map((r, i) => [
              i ? 'Random' : 'Active',
              r.correct,
              r.wrong,
              r.unresolved,
              r.medianCorrectScans ?? '—',
            ])
          ) +
          '<p>Open means unresolved. Scans is the median among correct locks only, including the initial scan. The budget is 15 scans. Random walk avoids immediate reversals when possible.</p>' +
          '<p>Known map, exact motion, eight grid beams and a finite set of starts. Results apply to this simulator only.</p>'
      );
    } else {
      const results = [evaluate(forest), evaluate(forest, true)];
      modal(
        'Sensor benchmark',
        '<p>400 independent synthetic runs per condition, balanced across four labels. Each run contributes one two-second window from inside the test segment.</p>' +
          table(
            ['Data', 'Correct', 'Wrong', 'Review'],
            results.map((r, i) => [i ? 'Shifted' : 'Reference', r.correct, r.wrong, r.review])
          ) +
          '<h3>Shifted data</h3><p>Weaker faults, higher noise, larger wheel calibration errors and intermittent scan updates. Rows are actual patterns and columns are model decisions.</p>' +
          table(
            ['Actual', 'OK', 'Slip', 'Bias', 'Freeze', 'Review'],
            results[1].counts.map((row, i) => [labels[i], ...row])
          ) +
          '<p>Training used 192 separate simulated runs. Real hardware performance is unknown. Mixed faults and idle intervals are outside the four training classes.</p>'
      );
    }
  };
}
module.exports = { main };
