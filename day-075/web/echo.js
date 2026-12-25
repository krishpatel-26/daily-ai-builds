'use strict';
const { $, icon, button, toggle, range, bars, modal, save } = require('./ui');
const { maps, parse } = require('../echo/maps');
const { episode } = require('../echo/episode');
const { compare } = require('../echo/compare');
const { renderer, palette } = require('./scene');

function setup() {
  let map,
    result,
    i = 0,
    seed = 42,
    reveal = false,
    flat = false,
    rate = 1,
    timer,
    custom = '';
  const frame = renderer($('scene'));
  let before = { x: 0, y: 0 },
    startTime = 0,
    lastPaint = 0;
  const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
  function draw(t = performance.now()) {
    if ($('echo').hidden || !result) return;
    const r = result.records[i],
      u = reduced ? 1 : Math.min(1, Math.max(0, (t - startTime) / 380));
    const f = u * u * (3 - 2 * u);
    frame(map, r, reveal ? result.truth : -1, flat, reduced ? 0 : t / 600, {
      x: before.x + (r.x - before.x) * f,
      y: before.y + (r.y - before.y) * f,
    });
  }
  function loop(t) {
    if (!reduced && t - lastPaint > 37 && !$('dialog').open) {
      draw(t);
      lastPaint = t;
    }
    requestAnimationFrame(loop);
  }
  function stop() {
    clearInterval(timer);
    timer = null;
  }
  function render() {
    const r = result.records[i],
      final = i === result.records.length - 1;
    if (final) stop();
    const pill = $('state'),
      label = map.starts[r.guess].label;
    const locked = r.status === 'locked';
    pill.textContent = locked
      ? result.outcome === 'correct'
        ? 'Located'
        : 'Wrong lock'
      : final
        ? 'Unresolved'
        : 'Seeking';
    pill.className = 'pill' + (locked ? (result.outcome === 'correct' ? ' ok' : ' fail') : '');
    bars(
      'belief',
      map.starts.map((a) => a.label),
      r.p,
      palette,
      true
    );
    $('scanNo').textContent = 'Scan ' + String(i + 1).padStart(2, '0');
    $('entropy').innerHTML = r.bits.toFixed(2) + ' <small>bits</small>';
    $('distance').innerHTML = r.distance + ' <small>' + (r.distance === 1 ? 'cell' : 'cells') + '</small>';
    $('nextlabel').textContent = final ? 'Decision' : 'Next move';
    const action = $('action'),
      exp = $('explain');
    if (locked) {
      action.innerHTML = icon(result.outcome === 'correct' ? 'check' : 'close') + 'Start ' + label;
      exp.textContent =
        'The estimate crossed 98.5%. Simulated ground truth was ' + map.starts[result.truth].label + '.';
    } else if (final) {
      action.innerHTML = icon('pause') + 'Hold position';
      exp.textContent =
        r.status === 'timeout'
          ? 'The scan budget ran out before a confident estimate.'
          : 'No common viewpoint within eight moves can distinguish these starts.';
    } else {
      const angle = { North: 0, East: 90, South: 180, West: 270 };
      action.innerHTML =
        r.action === 'Rescan'
          ? icon('radar') + 'Scan again'
          : icon('arrow', angle[r.action]) + 'Move ' + r.action.toLowerCase();
      const n = r.target?.path.length;
      exp.textContent = !r.target
        ? 'Pick a random legal step. Avoid an immediate reversal when possible.'
        : (n ? 'A viewpoint ' + n + (n === 1 ? ' move' : ' moves') + ' away' : 'Another scan here') +
          ' could resolve ' +
          r.target.bits.toFixed(2) +
          ' bits with an ideal sensor.';
    }
    $('good').textContent = r.z.filter((a) => a !== null).length + '/8 beams';
    $('readings').innerHTML = r.z
      .map(
        (v, k) =>
          '<div class="reading" title="' +
          (v === null ? 'Dropped' : v + ' clear cells') +
          '">' +
          [4, 3, 2, 1, 0]
            .map((x) => '<i class="' + (v !== null && x <= v ? 'active' : '') + '"></i>')
            .join('') +
          '<span>' +
          ['N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW'][k] +
          '</span></div>'
      )
      .join('');
    $('step').disabled = final;
    $('position').disabled = result.records.length === 1;
    range('position', i, Math.max(1, result.records.length - 1));
    button(
      'run',
      timer ? 'pause' : final ? 'reset' : 'play',
      timer ? 'Pause' : final ? 'Replay' : 'Run search'
    );
    $('run').disabled = final && !i;
    toggle('iso', !flat);
    toggle('plan', flat);
    toggle('truth', reveal);
    button('truth', 'eye', reveal ? 'Hide start' : 'Reveal start');
    draw();
  }
  function restart() {
    stop();
    i = 0;
    reveal = false;
    const key = $('map').value;
    map = parse(key === 'custom' ? custom : maps[key].text);
    const noise = +$('noise').value,
      loss = +$('loss').value;
    $('noiseVal').textContent = noise + '%';
    $('lossVal').textContent = loss + '%';
    range('noise');
    range('loss');
    result = episode(map, {
      truth: (seed + 1) % map.starts.length,
      seed,
      noise: noise / 100,
      loss: loss / 100,
      policy: $('policy').value,
    });
    before = result.records[0];
    render();
  }
  function jump(n, animate = false) {
    before = result.records[i];
    startTime = animate ? performance.now() : -1000;
    i = n;
    render();
  }
  function run() {
    if (timer) {
      stop();
      render();
      return;
    }
    if (i === result.records.length - 1) jump(0);
    timer = setInterval(() => jump(i + 1, true), 1220 / rate);
    render();
  }
  $('run').onclick = run;
  $('step').onclick = () => {
    stop();
    jump(i + 1, true);
  };
  $('reset').onclick = restart;
  $('speed').onclick = () => {
    rate = rate === 1 ? 2 : rate === 2 ? 0.5 : 1;
    $('speed').textContent = rate + '×';
    if (timer) {
      stop();
      run();
    }
  };
  $('position').oninput = (e) => {
    stop();
    jump(+e.target.value);
  };
  $('map').onchange = $('policy').onchange = $('noise').oninput = $('loss').oninput = restart;
  $('iso').onclick = () => {
    flat = false;
    render();
  };
  $('plan').onclick = () => {
    flat = true;
    render();
  };
  $('newRun').onclick = () => {
    seed++;
    restart();
  };
  $('truth').onclick = () => {
    reveal = !reveal;
    render();
  };
  $('exportMap').onclick = () => save('EchoNav-' + seed + '.json', { map: map.rows, ...result });
  $('edit').onclick = () => {
    stop();
    render();
    modal(
      'Edit the warehouse',
      '<p>Mark racks with <code>#</code>, floor with <code>.</code> and two to four possible starts with A through D. Enclose the map in walls.</p><textarea aria-label="Warehouse text" id="editor" spellcheck="false" wrap="off"></textarea><p id="err" role="alert"></p><button id="apply" class="primary">Test this map</button>'
    );
    $('editor').value = map.rows.join('\n');
    $('apply').onclick = () => {
      try {
        const candidate = parse($('editor').value);
        custom = candidate.rows.join('\n');
        if (!$('map').querySelector('[value="custom"]'))
          $('map').add(new Option('Custom layout', 'custom'));
        $('map').value = 'custom';
        restart();
        $('dialog').close();
      } catch (e) {
        $('err').textContent = e.message;
      }
    };
  };
  restart();
  requestAnimationFrame(loop);
  return {
    pause() {
      stop();
      render();
    },
    draw,
    compare: () => compare(map, { trials: 300, noise: result.noise, loss: result.loss }),
  };
}
module.exports = { setup };
