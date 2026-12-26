'use strict';
const fs=require('node:fs');
const read=p=>fs.readFileSync(p,'utf8');
const modules=fs.readdirSync('core').filter(p=>p.endsWith('.js')).map(p=>
 JSON.stringify('./'+p.slice(0,-3))+':function(module,require){\n'+read('core/'+p)+'\n}');
const code=`(function(){'use strict';
const mods={${modules.join(',\n')}},cache={};
function require(id){
 if(!cache[id]){const m=cache[id]={exports:{}};mods[id](m,require);}
 return cache[id].exports;
}
${read('web/plot.js')}
${read('web/app.js')}
})();`;
const html=read('web/index.html').replace('/*CSS*/',()=>read('web/style.css')).replace('/*JS*/',()=>code);
fs.mkdirSync('dist',{recursive:true});
fs.writeFileSync('dist/CoatLab.html',html);
