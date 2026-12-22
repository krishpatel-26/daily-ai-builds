// Quote-aware CSV. Reject malformed rows instead of silently dropping records.
export function parseCSV(text) {
  if(typeof text!=='string' || text.length>4000000) throw Error('CSV must be under 4 million characters.');
  text=text.replace(/^\uFEFF/,'').replace(/\r\n?/g,'\n');
  const rows=[];
  let row=[],field='',quoted=false,closed=false;
  for(let i=0;i<=text.length;i++) {
    const c=i===text.length?'\n':text[i];
    if(quoted) {
      if(c!=='"') field+=c;
      else if(text[i+1]==='"') {field+='"';i++;}
      else {quoted=false;closed=true;}
    } else if(c===',' || c==='\n') {
      row.push(field.trim());
      if(row.length>32) throw Error('Too many columns.');
      field='';closed=false;
      if(c==='\n') {
        if(row.length>1 || row[0]) rows.push(row);
        if(rows.length>25001) throw Error('At most 25,000 data rows.');
        row=[];
      }
    } else if(closed) throw Error('Unexpected text after a closing quote.');
    else if(c==='"') {
      if(field) throw Error('Unexpected quote.');
      quoted=true;
    } else field+=c;
  }
  if(quoted) throw Error('Unclosed CSV quote.');
  if(rows.length<2) throw Error('Include a header and records.');
  return rows;
}

export function toCSV(rows) {
  return rows.map(row=>row.map(value=>{
    let s=String(value??'');
    if(/^[\s]*[=+@-]/.test(s)) s="'"+s;
    return /[",\r\n]/.test(s)?'"'+s.replaceAll('"','""')+'"':s;
  }).join(',')).join('\r\n')+'\r\n';
}
