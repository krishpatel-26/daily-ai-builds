"""Deterministic capacity planning across 1–3 manufacturing shifts. No PLC interface."""
from dataclasses import dataclass,asdict
from math import floor,isfinite
@dataclass(frozen=True)
class Shift:
    label: str
    planned_minutes: float=480
    breaks_minutes: float=30
    downtime_minutes: float=30
    cycle_seconds: float=85
    yield_fraction: float=0.98

def evaluate(s:Shift)->dict:
    nums=[s.planned_minutes,s.breaks_minutes,s.downtime_minutes,s.cycle_seconds,s.yield_fraction]
    if not all(isfinite(x) for x in nums): raise ValueError('Nonfinite numeric input')
    if s.planned_minutes<=0 or s.breaks_minutes<0 or s.downtime_minutes<0 or s.cycle_seconds<=0:
        raise ValueError('Invalid shift duration')
    if not 0<=s.yield_fraction<=1: raise ValueError('Invalid yield')
    if s.breaks_minutes+s.downtime_minutes>s.planned_minutes:
        raise ValueError('Breaks and downtime exceed shift')
    run=s.planned_minutes-s.breaks_minutes-s.downtime_minutes
    units=floor(run*60/s.cycle_seconds)
    good=floor(units*s.yield_fraction)
    availability=run/(s.planned_minutes-s.breaks_minutes) if s.planned_minutes>s.breaks_minutes else 0
    return {'label':s.label,'planned_minutes':s.planned_minutes,'production_minutes':round(run,3),
        'cycles':units,'good_parts':good,'rejected_parts':units-good,
        'ideal_parts_per_hour':round(3600/s.cycle_seconds,3),
        'availability':round(availability,4),
        'quality':round(good/units,4) if units else 0,
        'data':asdict(s),
        'note':'Discrete floor rounding; fixed cycle and downtime assumptions, not plant OEE.'}

def plan(shifts:list[Shift])->dict:
    if not 1<=len(shifts)<=3: raise ValueError('Supply one to three shifts')
    labels=[s.label for s in shifts]
    if len(set(labels))!=len(labels):raise ValueError('Duplicate shift labels')
    rows=[evaluate(s) for s in shifts]
    return {'shifts':rows,'total_good_parts':sum(r['good_parts'] for r in rows),
        'total_cycles':sum(r['cycles'] for r in rows),
        'total_production_hours':round(sum(r['production_minutes'] for r in rows)/60,3),
        'warning':'The result is a synthetic planning estimate, not guaranteed throughput.'}

def compare(base:Shift,shift_counts=(1,2,3))->list[dict]:
    if not shift_counts or len(shift_counts)>12:raise ValueError('Invalid comparison list')
    if any(type(n) is not int or not 1<=n<=3 for n in shift_counts):raise ValueError('Shift count must be 1–3')
    return [{'shift_count':n,**{k:v for k,v in plan([Shift(**{**asdict(base),'label':f'Shift {i+1}'}) for i in range(n)]).items()
             if k in ('total_good_parts','total_cycles','total_production_hours')}} for n in shift_counts]

def savings_per_day(parts:int,seconds_saved:float)->dict:
    if type(parts) is not int or parts<0 or not isfinite(seconds_saved) or seconds_saved<0:
        raise ValueError('Invalid savings inputs')
    total=parts*seconds_saved
    return {'parts':parts,'saved_seconds_per_cycle':seconds_saved,'saved_hours':round(total/3600,3),
            'note':'Gross avoided cycle time; does not automatically translate into equivalent available production capacity.'}
