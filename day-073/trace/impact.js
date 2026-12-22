import {descendants,pathTo} from './reach.js';
import {toCSV} from './csv.js';

export function trace(graph,suspects) {
  if(!suspects.length || suspects.some(id=>graph.nodes.get(id)?.type!=='lot')) throw Error('Select at least one existing lot.');
  const hits=descendants(graph,suspects);
  const gaps=descendants(graph,Array.from(graph.nodes.values()).filter(n=>n.missing.length).map(n=>n.id));
  const counts={linked:0,unknown:0,other:0};
  const stages={Packed:0,Shipped:0,Returned:0};
  const orders=graph.orders.map(({id,stage})=>{
    const status=hits.has(id)?'linked':gaps.has(id)?'unknown':'other';
    counts[status]++;
    if(status==='linked') stages[stage]++;
    const path=pathTo(hits,id), gap=pathTo(gaps,id);
    const unresolved=gap.length?graph.nodes.get(gap[0]).missing:[];
    return {id,status,stage,path,gap,unresolved};
  });
  return {suspects:[...new Set(suspects)],orders,counts,stages};
}
export function impactCSV(result,includeOther=false) {
  const rows=[['order','stage','status','selected_lots','one_link_path','one_gap_path','missing_parents']];
  for(const o of result.orders) if(includeOther||o.status!=='other') {
    rows.push([o.id,o.stage,o.status,result.suspects.join('|'),o.path.join(' > '),o.gap.join(' > '),o.unresolved.join('|')]);
  }
  return toCSV(rows);
}
