"""Dimension-aware scalar conversions and provenance-preserving field comparison."""
from dataclasses import dataclass
from decimal import Decimal,InvalidOperation
from collections import Counter

# Multipliers convert quantities to the canonical base unit of each dimension.
UNITS={
 'mm':('length',Decimal('0.001'),'m'),'cm':('length',Decimal('0.01'),'m'),
 'm':('length',Decimal('1'),'m'),'in':('length',Decimal('0.0254'),'m'),
 'kg':('mass',Decimal('1'),'kg'),'g':('mass',Decimal('0.001'),'kg'),
 'lb':('mass',Decimal('0.45359237'),'kg'),
 's':('time',Decimal('1'),'s'),'ms':('time',Decimal('0.001'),'s'),
 'min':('time',Decimal('60'),'s'),
 'N':('force',Decimal('1'),'N'),'kN':('force',Decimal('1000'),'N'),
 'Nm':('moment',Decimal('1'),'Nm'),'Nmm':('moment',Decimal('0.001'),'Nm'),
 'bar':('pressure',Decimal('100000'),'Pa'),
 'Pa':('pressure',Decimal('1'),'Pa'),'kPa':('pressure',Decimal('1000'),'Pa'),
 'MPa':('pressure',Decimal('1000000'),'Pa'),
}
def number(x):
 try:
  n=Decimal(str(x))
  if not n.is_finite():raise ValueError('Nonfinite magnitude')
  return n
 except (InvalidOperation,ValueError) as e:raise ValueError('Invalid numeric magnitude') from e

def convert(value,from_unit,to_unit)->dict:
 if from_unit not in UNITS or to_unit not in UNITS:raise ValueError('Unknown unit')
 src=UNITS[from_unit];dst=UNITS[to_unit]
 if src[0]!=dst[0]:raise ValueError(f'Dimension mismatch: {src[0]} vs {dst[0]}')
 amount=number(value);result=amount*src[1]/dst[1]
 return {'input':str(amount),'from_unit':from_unit,'to_unit':to_unit,
  'dimension':src[0],'converted':str(result.normalize()),
  'canonical_value':str((amount*src[1]).normalize()),'canonical_unit':src[2]}

def reconcile(expected:list[dict],actual:list[dict],relative_tolerance='0.001')->dict:
 tol=number(relative_tolerance)
 if tol<0:raise ValueError('Negative tolerance')
 seen=Counter(str(x.get('key','')) for x in actual)
 ref_seen=Counter(str(x.get('key','')) for x in expected)
 if any(not k or n!=1 for k,n in ref_seen.items()):raise ValueError('Reference keys must be unique and nonempty')
 observed={str(x.get('key','')):x for x in actual}
 findings=[]
 for row in expected:
  k=str(row['key']); r=observed.get(k)
  if not r:status='MISSING'
  elif seen[k]>1:status='DUPLICATE'
  else:
   try:
    ref=convert(row['value'],row['unit'],row['unit'])
    got=convert(r['value'],r['unit'],row['unit'])
    a=number(ref['converted']);b=number(got['converted'])
    err=abs(b-a);scale=max(abs(a),Decimal('1e-12'))
    status='MATCH' if err<=tol*scale else 'OUT_OF_TOLERANCE'
   except (ValueError,KeyError):status='INCOMPATIBLE_UNIT'
   if status=='MATCH' and not str(r.get('source','')).strip():status='MISSING_CITATION'
  findings.append({'key':k,'expected_value':row.get('value'),'expected_unit':row.get('unit'),
     'actual_value':r.get('value') if r else None,'actual_unit':r.get('unit') if r else None,
     'source':r.get('source') if r else None,'status':status})
 unexpected=sorted(set(seen)-set(ref_seen))
 return {'reference_fields':len(expected),'matched':sum(x['status']=='MATCH' for x in findings),
  'findings':findings,'unexpected_keys':unexpected,'relative_tolerance':str(tol),
  'note':'Numerical comparison assumes compatible physical quantities and curated reference values; citations are not independently verified.'}
