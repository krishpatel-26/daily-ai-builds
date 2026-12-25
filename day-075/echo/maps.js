'use strict';
const maps = {
  aisles: {
    name: 'Twin racks',
    text: `###################
#.................#
#..#.........#.#..#
#......#..#....#..#
##...#.#...#.#...##
##...#.#...#.#...##
##...#.#...#.#...##
##...#.#...#.#...##
##...#.#...#.#...##
##...#.#...#.#...##
##.A.#.#.B.#.#.C.##
##...#.#...#.#...##
##...#.#...#.#...##
#.................#
#.................#
###################`,
  },
  dock: {
    name: 'Freight depot',
    text: `###################
#...#.........#...#
#.........#.......#
##...#.#...#.#...##
##...#.#...#.#...##
##...#.#...#.#...##
##.A.#.#.B.#.#.C.##
##...#.#...#.#...##
##...#.#...#.#...##
##...#.#...#.#...##
#.................#
###....#.....#....#
###################`,
  },
  mirror: {
    name: 'Perfect symmetry',
    text: `###################
#.....#.....#.....#
#.#.#.#.#.#.#.#.#.#
#.#.#.#.#.#.#.#.#.#
#.....#.....#.....#
#.#.#.#.#.#.#.#.#.#
#.#A#.#.#B#.#.#C#.#
#.#.#.#.#.#.#.#.#.#
#.....#.....#.....#
#..#..#..#..#..#..#
#.....#.....#.....#
###################`,
  },
};
function parse(text) {
  if (typeof text !== 'string' || text.length > 2000) throw Error('Expected a short text map.');
  const rows = text.trim().split(/\r?\n/);
  const w = rows[0].length,
    h = rows.length;
  if (w < 5 || h < 5 || w > 28 || h > 22) throw Error('Use 5–28 columns and 5–22 rows.');
  const starts = [];
  rows.forEach((row, y) => {
    if (row.length !== w || /[^.#A-D]/.test(row))
      throw Error('Check width and characters on row ' + (y + 1) + '.');
    if (row[0] !== '#' || row.at(-1) !== '#' || ((y === 0 || y === h - 1) && /[^#]/.test(row)))
      throw Error('Surround the entire map with # walls.');
    [...row].forEach((label, x) => {
      if (/[A-D]/.test(label)) starts.push({ label, x, y });
    });
  });
  starts.sort((a, b) => a.label.localeCompare(b.label));
  if (
    starts.length < 2 ||
    starts.length > 4 ||
    starts.map((s) => s.label).join('') !== 'ABCD'.slice(0, starts.length)
  )
    throw Error('Mark each starting cell once. Use AB, ABC or ABCD.');
  return { rows, w, h, starts };
}
const free = (m, x, y) =>
  Number.isInteger(x) &&
  Number.isInteger(y) &&
  x >= 0 &&
  y >= 0 &&
  x < m.w &&
  y < m.h &&
  m.rows[y][x] !== '#';
module.exports = { maps, parse, free };
