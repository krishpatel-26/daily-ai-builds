'use strict';
const fs = require('node:fs'),
  path = require('node:path').posix;
const { train } = require('./drift/forest');
const read = (file) => fs.readFileSync(file, 'utf8');
const mods = new Map();
function collect(file) {
  if (mods.has(file)) return;
  mods.set(file, '');
  const body = read(file + '.js').replace(/require\('(\.\.?\/[^']+)'\)/g, (_, relative) => {
    const name = path.normalize(path.join(path.dirname(file), relative));
    if (!/^(core|echo|drift|web)\/[a-z]+$/.test(name)) throw Error(name);
    collect(name);
    return 'require(' + JSON.stringify(name) + ')';
  });
  mods.set(file, body);
}
collect('web/main');
const bundles = Array.from(
  mods,
  ([name, body]) => JSON.stringify(name) + ':function(module,require){\n' + body + '\n}'
);
const script = `(function(){
const registry={${bundles.join(',\n')}},cache={};
function require(name){
  if (!Object.hasOwn(registry,name)) throw Error('Bad module '+name);
  if(!cache[name]){
    const module=cache[name]={exports:{}};
    registry[name](module,require);
  }
  return cache[name].exports;
}
require('web/main').main(${JSON.stringify(train())});
})();`;
if (/<\/script/i.test(script)) throw Error('Unsafe inline content');
const html = read('web/index.html')
  .replace('/* style */', () => read('web/style.css'))
  .replace('/* bundle */', () => script);
fs.mkdirSync('dist', { recursive: true });
fs.writeFileSync('dist/VectorLab.html', html);
console.log('Built dist/VectorLab.html from', mods.size, 'modules');
