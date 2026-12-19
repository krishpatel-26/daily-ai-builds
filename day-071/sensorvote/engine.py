"""Auditable sensor voting with unknown states, disagreement and freshness checks."""
from dataclasses import dataclass,asdict
from collections import Counter
from math import isfinite
@dataclass(frozen=True)
class Reading:
    name: str
    detected: bool | None
    healthy: bool
    timestamp_s: float
    source: str=''

def evaluate(readings:list[Reading],now_s:float,max_age_s:float=2.0,
             policy:str='unanimous')->dict:
    if policy not in ('unanimous','majority'):raise ValueError('Unsupported policy')
    if not isfinite(now_s) or not isfinite(max_age_s) or max_age_s<=0:raise ValueError('Invalid time settings')
    if not 2<=len(readings)<=8:raise ValueError('Expect two to eight sensors')
    names=[r.name for r in readings]
    if any(not n.strip() for n in names) or len(set(names))!=len(names):raise ValueError('Missing or duplicated sensor name')
    issues=[];valid=[]
    for r in readings:
        if not isfinite(r.timestamp_s):raise ValueError('Nonfinite timestamp')
        flags=[]
        if not r.healthy:flags.append('UNHEALTHY')
        if r.timestamp_s>now_s:flags.append('FUTURE_TIMESTAMP')
        elif now_s-r.timestamp_s>max_age_s:flags.append('STALE')
        if r.detected is None:flags.append('UNKNOWN_STATE')
        if type(r.detected) not in (bool,type(None)):flags.append('INVALID_STATE')
        if not r.source.strip():flags.append('MISSING_SOURCE')
        if flags:issues.append({'name':r.name,'flags':flags})
        else:valid.append(r)
    true_count=sum(r.detected is True for r in valid)
    false_count=sum(r.detected is False for r in valid)
    if true_count and false_count:issues.append({'name':'ensemble','flags':['SENSOR_DISAGREEMENT']})
    if policy=='unanimous':
        decision=valid[0].detected if len(valid)==len(readings) and len({r.detected for r in valid})==1 else None
    else:
        # A failed sensor cannot be silently ignored as proof of a safe decision.
        decision=True if len(valid)==len(readings) and true_count>len(readings)/2 else (
            False if len(valid)==len(readings) and false_count>len(readings)/2 else None)
    return {'policy':policy,'decision':decision,'decision_label':'PRESENT' if decision is True else ('ABSENT' if decision is False else 'REVIEW'),
        'true_count':true_count,'false_count':false_count,'valid_sensors':len(valid),
        'total_sensors':len(readings),'issues':issues,'review_required':decision is None or bool(issues),
        'limitations':'Quality/process decision only; not a safety-rated protective function.'}

def batch(samples:list[dict])->dict:
    if len(samples)>1000:raise ValueError('Too many observations')
    results=[evaluate([Reading(**r) for r in s['readings']],s['now_s'],s.get('max_age_s',2),s.get('policy','unanimous')) for s in samples]
    return {'samples':len(results),'review_required':sum(r['review_required'] for r in results),'results':results}
