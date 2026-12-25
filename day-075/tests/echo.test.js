'use strict';
const test = require('node:test'),
  assert = require('node:assert/strict');
const { maps, parse, free } = require('../echo/maps');
const { scan, observe } = require('../echo/sensor');
const { stream } = require('../core/random');
const { entropy, predict, update, information } = require('../echo/belief');
const { plan, available } = require('../echo/planner');
const { episode, limit } = require('../echo/episode');
const { compare } = require('../echo/compare');
const map = parse(maps.aisles.text),
  mirror = parse(maps.mirror.text);
const uniform = [1 / 3, 1 / 3, 1 / 3];
const near = (a, b) => assert.ok(Math.abs(a - b) < 1e-10);
test('every preset has three legal starts', () => {
  for (const m of Object.values(maps)) {
    const x = parse(m.text);
    assert.equal(x.starts.length, 3);
    assert.ok(x.starts.every((s) => free(x, s.x, s.y)));
  }
});
test('malformed geometry and ambiguous labels fail', () => {
  for (const s of [
    maps.aisles.text.replace('B', 'A'),
    maps.aisles.text.replace('A', '?'),
    maps.aisles.text.slice(1),
    maps.aisles.text.replace('#', '.'),
    '#'.repeat(2001),
  ])
    assert.throws(() => parse(s));
});
test('the robot cannot see through touching corners', () => {
  const m = parse('#####\n#A#.#\n##..#\n#..B#\n#####');
  assert.deepEqual(scan(m, 1, 1), Array(8).fill(0));
  assert.throws(() => scan(m, 0, 0));
});
test('all three starts look identical at first', () => {
  const s = predict(map, 0, 0);
  assert.deepEqual(s[0], s[1]);
  assert.deepEqual(s[1], s[2]);
  near(information(uniform, s), 0);
});
test('missing data is uninformative', () => {
  const z = observe(Array(8).fill(1), stream(44), 0.1, 1);
  const p = [0.1, 0.2, 0.7];
  update(p, predict(map, 0, 3), z, 0.12).forEach((x, i) => near(x, p[i]));
});
test('Bayes update agrees with one-beam likelihood ratio', () => {
  const p = update([0.5, 0.5], [Array(8).fill(1), Array(8).fill(2)], [1, ...Array(7).fill(null)], 0.2);
  near(p[0] / p[1], 16);
  near(p[0] + p[1], 1);
});
test('sensor bounds and observation alphabet are enforced', () => {
  assert.throws(() => observe([], stream(34), -0.1, 0.2));
  assert.throws(() => update(uniform, predict(map, 0, 0), Array(8).fill(5), 0.2));
});
test('entropy matches perfect separation', () => {
  near(entropy([1, 0]), 0);
  near(information(uniform, [[1], [2], [3]]), Math.log2(3));
});
test('planner can look past identical local views', () => {
  const initial = { x: 0, y: 0, p: uniform };
  assert.equal(plan(map, initial, 1), null);
  const target = plan(map, initial);
  assert.equal(target.path.length, 3);
  near(target.bits, Math.log2(3));
});
test('unobservability is explicit', () => {
  for (const truth of [0, 1, 2]) {
    const e = episode(mirror, { truth });
    assert.equal(e.outcome, 'unresolved');
    assert.equal(e.records[0].status, 'ambiguous');
  }
});
test('all missing scans exhaust the budget', () => {
  const e = episode(map, { loss: 1 });
  assert.equal(e.records.length, limit + 1);
  assert.equal(e.outcome, 'unresolved');
});
test('an unseen true start does not influence the opening plan', () => {
  const paths = [0, 1, 2].map((truth) => episode(map, { truth }).records[0].target);
  assert.deepEqual(paths[0], paths[1]);
  assert.deepEqual(paths[1], paths[2]);
});
test('every simulated step is traversable for all hypotheses', () => {
  for (const scenario of Object.values(maps)) {
    const m = parse(scenario.text);
    for (const policy of ['active', 'random'])
      for (let seed = 0; seed < 40; seed++) {
        const { records } = episode(m, { seed, truth: seed % 3, policy, noise: 0.31, loss: 0.42 });
        records.forEach(({ x, y, p }, i) => {
          near(
            p.reduce((a, b) => a + b),
            1
          );
          assert.ok(p.every(Number.isFinite));
          assert.ok(m.starts.every((s) => free(m, s.x + x, s.y + y)));
          if (i) {
            const prev = records[i - 1];
            assert.ok(
              (prev.x === x && prev.y === y) ||
                available(m, prev.x, prev.y).some(([u, v]) => x === prev.x + u && y === prev.y + v)
            );
          }
        });
      }
  }
});
test('benchmark includes failures in denominators', () => {
  const r = compare(map, { trials: 30 });
  assert.deepEqual(r, compare(map, { trials: 30 }));
  for (const s of r) assert.equal(s.correct + s.wrong + s.unresolved, 30);
});
test('every benchmark count matches the recorded fixture', () => {
  for (const [key, m] of Object.entries(maps))
    assert.deepEqual(compare(parse(m.text), { trials: 300 }), require('../docs/results.json').echo[key]);
});
