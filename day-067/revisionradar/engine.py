"""Compare structured document fields and source identifiers across revisions."""
from collections import Counter
from decimal import Decimal, InvalidOperation
import re
def norm(v):
    return re.sub(r'\s+',' ',str(v).strip()).casefold()

def index_records(rows:list[dict]) -> dict:
    out={}
    for row in rows:
        key=str(row.get('key','')).strip()
        if not key: raise ValueError('Every record needs a key')
        out.setdefault(key,[]).append(row)
    return out

def compare(old:list[dict], new:list[dict]) -> dict:
    old_idx=index_records(old); new_idx=index_records(new)
    changes=[]
    for key in sorted(set(old_idx)|set(new_idx)):
        a=old_idx.get(key,[]); b=new_idx.get(key,[])
        if len(a)>1 or len(b)>1:
            status='AMBIGUOUS_DUPLICATES'
        elif not a: status='ADDED'
        elif not b: status='REMOVED'
        elif norm(a[0].get('value',''))==norm(b[0].get('value','')): status='UNCHANGED'
        else: status='CHANGED'
        changes.append({'key':key,'status':status,
            'old_value':a[0].get('value') if len(a)==1 else None,
            'new_value':b[0].get('value') if len(b)==1 else None,
            'old_source':a[0].get('source') if len(a)==1 else None,
            'new_source':b[0].get('source') if len(b)==1 else None})
    counts=dict(Counter(r['status'] for r in changes))
    return {'fields_compared':len(changes),'counts':counts,'changes':changes,
        'requires_review':[c for c in changes if c['status'] in ('CHANGED','ADDED','REMOVED','AMBIGUOUS_DUPLICATES')],
        'limitations':'Inputs are already extracted structured records; no automatic PDF parsing or semantic equivalence.'}

def numeric_delta(old_value,new_value) -> dict:
    try:
        a=Decimal(str(old_value).strip()); b=Decimal(str(new_value).strip())
    except (InvalidOperation, ValueError): return {'comparable':False,'reason':'Values are not plain numeric strings'}
    if not a.is_finite() or not b.is_finite(): return {'comparable':False,'reason':'Non-finite number'}
    delta=b-a
    return {'comparable':True,'difference':str(delta),
        'percentage_change':str((delta/a)*100) if a!=0 else None,
        'note':'No unit conversion; verify unit consistency first.'}

def check_sources(rows:list[dict])->dict:
    missing=[str(r.get('key','')) for r in rows if not str(r.get('source','')).strip()]
    return {'record_count':len(rows),'uncited_keys':missing,'complete':not missing}
