'use strict';
const $ = (id) => document.getElementById(id);
const icons = {
  radar: 'M12 12l8-8 M18 12a6 6 0 1 1-6-6 M22 12A10 10 0 1 1 12 2 M11 12h2',
  wave: 'M2 12h3l3-9 4 18 4-14 2 5h4',
  chart: 'M4 20V10m7 10V4m7 16V8',
  help: 'M22 12A10 10 0 1 1 2 12A10 10 0 1 1 22 12 M9 9a3 3 0 1 1 5 2l-2 2v1 M12 17h.01',
  layers: 'M2 7l10-5 10 5-10 5L2 7zm0 5 10 5 10-5M2 17l10 5 10-5',
  fork: 'M12 21V10m0 4-8-8m8 8 8-8M4 12V6h6m10 6V6h-6',
  export: 'M12 3v12m-5-5 5 5 5-5M4 15v5h16v-5',
  import: 'M12 15V3m-5 5 5-5 5 5M4 15v5h16v-5',
  step: 'M5 4l12 8-12 8z M19 5v14',
  reset: 'M4 11a8 8 0 1 1 2 7M4 4v7h7',
  dice: 'M5 3h14q2 0 2 2v14q0 2-2 2H5q-2 0-2-2V5q0-2 2-2 M8 8h.4 M12 12h.4 M16 16h.4',
  edit: 'M14 5l5 5M4 20l5-1L21 7l-4-4L5 15z',
  close: 'M5 5l14 14M19 5 5 19',
  play: 'M6 4v16l13-8z',
  pause: 'M7 5v14m10 0V5',
  eye: 'M1.5 12q10.5-16 21 0-10.5 16-21 0zm13.5 0a3 3 0 1 1-6 0 3 3 0 1 1 6 0',
  arrow: 'M12 21V3m-7 7 7-7 7 7',
  check: 'M4 12l5 5L20 6',
};
function icon(name, angle = 0) {
  return (
    '<svg aria-hidden="true" width="17" height="17" viewBox="0 0 24 24" style="transform:rotate(' +
    angle +
    'deg)" fill="' +
    (name === 'play' ? 'currentColor' : 'none') +
    '" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="' +
    (name === 'pause' ? 4 : 1.85) +
    '"><path d="' +
    icons[name] +
    '"/></svg>'
  );
}
function init() {
  document
    .querySelectorAll('[data-icon]')
    .forEach((b) => b.insertAdjacentHTML('afterbegin', icon(b.dataset.icon)));
  $('close').onclick = () => $('dialog').close();
}
function button(id, name, text) {
  $(id).innerHTML = icon(name) + text;
}
function toggle(id, value, cls = 'on') {
  $(id).classList.toggle(cls, value);
  $(id).setAttribute('aria-pressed', String(value));
}
function range(id, value, max) {
  const el = $(id);
  if (max !== undefined) el.max = max;
  if (value !== undefined) el.value = value;
  el.style.setProperty('--p', (100 * (+el.value - +el.min)) / Math.max(1, +el.max - +el.min) + '%');
}
function bars(id, names, values, colors, badges = false) {
  const el = $(id);
  if (el.children.length !== names.length)
    el.innerHTML = names
      .map(
        (name, i) =>
          '<div class="prob" style="--c:' +
          colors[i] +
          '">' +
          (badges ? '<em>' + name + '</em>' : '<span>' + name + '</span>') +
          '<div class="track"><div class="fill"></div></div><b></b></div>'
      )
      .join('');
  [...el.children].forEach((row, i) => {
    row.querySelector('.fill').style.width = values[i] * 100 + '%';
    row.querySelector('b').textContent = (values[i] * 100).toFixed(1) + '%';
  });
}
function modal(title, body) {
  $('dialogTitle').textContent = title;
  $('dialogBody').innerHTML = body;
  if (!$('dialog').open) $('dialog').showModal();
  $('dialog').scrollTop = 0;
}
function save(name, data) {
  const json = name.endsWith('.json');
  const a = document.createElement('a');
  a.download = name;
  a.href = URL.createObjectURL(
    new Blob([json ? JSON.stringify(data, null, 2) : data], {
      type: json ? 'application/json' : 'text/csv',
    })
  );
  document.body.append(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(a.href), 2500);
}
let hide;
function toast(text) {
  $('toast').textContent = text;
  $('toast').hidden = false;
  clearTimeout(hide);
  hide = setTimeout(() => ($('toast').hidden = true), 4500);
}
module.exports = { $, init, icon, button, toggle, range, bars, modal, save, toast };
