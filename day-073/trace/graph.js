import {parseCSV} from './csv.js';

const validID=/^[a-zA-Z0-9][a-zA-Z0-9._:-]{0,47}$/;
export function graphFromCSV(text) {
  const [header,...rows]=parseCSV(text);
  if(header.join('|')!=='id|type|parents|stage' || header.length!==4) throw Error('Use id,type,parents,stage as the CSV header.');
  const nodes=new Map(),orders=[],lots=[];
  for(const row of rows) {
    const [id,type,raw,stage]=row;
    if(row.length!==4 || !validID.test(id)) throw Error('Invalid row or ID: '+id.slice(0,48));
    if(nodes.has(id)) throw Error('Duplicate ID: '+id);
    if(!['lot','assembly','order'].includes(type)) throw Error('Invalid type for '+id);
    const parents=raw?raw.split('|').map(p=>p.trim()):[];
    if(parents.length>20 || new Set(parents).size!==parents.length ||
       parents.some(p=>p!=='?'&&!validID.test(p))) throw Error('Invalid parent list for '+id);
    if(type==='lot' && parents.length) throw Error('A lot must be a source: '+id);
    if(type!=='lot' && !parents.length) parents.push('?');
    if(type==='order' ? !['Packed','Shipped','Returned'].includes(stage) : stage!=='') throw Error('Invalid stage for '+id);
    const node={id,type,parents,stage,children:[],missing:[],level:0};
    nodes.set(id,node);
    if(type==='order') orders.push(node);
    if(type==='lot') lots.push(id);
  }
  if(!orders.length || !lots.length) throw Error('Include both source lots and orders.');
  // Kahn's algorithm also bounds explanation path lengths and catches disconnected cycles.
  const queue=[];
  for(const node of nodes.values()) {
    node.pending=0;
    for(const parent of node.parents) {
      const p=nodes.get(parent);
      if(!p) node.missing.push(parent);
      else {
        if(p.type==='order') throw Error('Orders must be terminal: '+p.id);
        p.children.push(node.id);
        node.pending++;
      }
    }
    if(node.pending===0) queue.push(node);
  }
  for(let i=0;i<queue.length;i++) {
    const parent=queue[i];
    for(const child of parent.children) {
      const node=nodes.get(child);
      node.level=Math.max(node.level,parent.level+1);
      if(node.level>64) throw Error('More than 64 assembly steps.');
      if(--node.pending===0) queue.push(node);
    }
  }
  if(queue.length!==nodes.size) throw Error('Cycle detected in material records.');
  return {nodes,orders,lots:lots.sort()};
}
