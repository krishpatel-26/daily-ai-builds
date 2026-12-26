'use strict';
function settings(options = {}) {
  const s = { passes: 9, width: 8, dose: 80, pattern: 'starved', ...options };
  for (const [key, min, max] of [
    ['passes', 4, 14],
    ['width', 4, 14],
    ['dose', 25, 110],
  ]) {
    if (!Number.isInteger(s[key]) || s[key] < min || s[key] > max) throw Error('Invalid ' + key);
  }
  if (!['even', 'starved', 'patch', 'heavy'].includes(s.pattern)) throw Error('Unknown fault');
  return s;
}
module.exports = { settings };
