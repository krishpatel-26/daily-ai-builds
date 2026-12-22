// Inline our small, static graph of named ESM imports into an offline HTML file.
// Every module gets a separate scope. Reject unsupported syntax during development.
import {readFileSync,writeFileSync,mkdirSync} from 'node:fs';
import {dirname,resolve} from 'node:path';
import {fileURLToPath} from 'node:url';
const root=dirname(fileURLToPath(import.meta.url));
const read=file=>readFileSync(file,'utf8');
const modules=new Map(), output=[];
function compile(path) {
  if(modules.has(path)) return modules.get(path);
  const name='unit'+modules.size;
  modules.set(path,name);
  const exports=[];
  const body=read(path).replace(/^import\s*\{([^}]+)\}\s*from\s*'([^']+)';/gm,
    (_,keys,file)=>'const {'+keys+'}='+compile(resolve(dirname(path),file))+';')
    .replace(/^export (function|const) ([\w$]+)/gm,(_,type,id)=>{
      exports.push(id);return type+' '+id;
    });
  if(/^(?:import|export)\b/m.test(body)||/<\/script/i.test(body)) throw Error('Unsupported module '+path);
  output.push('const '+name+'=(()=>{\n'+body+'\nreturn {'+exports.join(',')+'};\n})();');
  return name;
}
compile(resolve(root,'web/app.js'));
const html=read(resolve(root,'web/index.html'))
  .replace('<link rel="stylesheet" href="style.css">',()=>'<style>'+read(resolve(root,'web/style.css'))+'</style>')
  .replace('<script type="module" src="./app.js"></script>',()=>'<script>\n"use strict";\n'+output.join('\n')+'\n</script>');
mkdirSync(resolve(root,'dist'),{recursive:true});
writeFileSync(resolve(root,'dist/KitSight-LotLens.html'),html);
console.log('Built dist/KitSight-LotLens.html');
