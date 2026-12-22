import {toCSV} from '../trace/csv.js';

// A deterministic production history, independent of the tracing implementation.
// A feeder change spans two subassemblies. Six separate scans were not recorded.
export const demoLots=['S-04','N-17','W-09'];
export function records() {
  const rows=[['id','type','parents','stage']];
  for(const lot of ['S-04','S-05','N-17','N-18','N-19','W-09','W-10']) rows.push([lot,'lot','','']);
  for (const [id,parent] of [['BIN-21','N-17'],['BIN-22','N-17'],['BIN-23','N-18'],['BIN-24','N-19'],['BIN-25','?']]) {
    rows.push([id,'assembly',parent,'']);
  }
  for(let i=0;i<1000;i++) {
    const rank=((i-42)*263+1000000)%1000;
    const feeder=rank<19?21:rank<37?22:rank<43?25:rank<600?23:24;
    const screw=i%4===2?'S-04':'S-05', washer=i%5===2?'W-09':'W-10';
    const id=1000+i;
    rows.push(['KIT-'+id,'assembly',[screw,'BIN-'+feeder,washer].join('|'),'']);
    const stage=i===42?'Packed':rank%13===1?'Returned':rank%3===0?'Packed':'Shipped';
    rows.push(['ORD-'+id,'order','KIT-'+id,stage]);
  }
  return toCSV(rows);
}
