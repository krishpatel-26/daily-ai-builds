// Multi-source breadth-first traversal stores one shortest witness per node.
export function descendants(graph,roots) {
  const prev=new Map(), queue=[];
  for(const root of roots) {
    if(!graph.nodes.has(root)) throw Error('Unknown node: '+root);
    if(!prev.has(root)) {queue.push(root); prev.set(root,null);}
  }
  for(let i=0;i<queue.length;i++) {
    for(const next of graph.nodes.get(queue[i]).children) if(!prev.has(next)) {
      prev.set(next,queue[i]);
      queue.push(next);
    }
  }
  return prev;
}
export function pathTo(prev,id) {
  if(!prev.has(id)) return [];
  const path=[];
  while(id!==null) {path.push(id); id=prev.get(id);}
  return path.reverse();
}
export function origins(graph,id) {
  if(!graph.nodes.has(id)) throw Error('Unknown record.');
  const seen=new Set([id]), lots=[],missing=[];
  for(const next of seen) {
    const node=graph.nodes.get(next);
    if(node.type==='lot') lots.push(next);
    for(const parent of node.parents) {
      if(graph.nodes.has(parent)) seen.add(parent);
      else missing.push({node:next,parent});
    }
  }
  return {lots:lots.sort(),missing};
}
