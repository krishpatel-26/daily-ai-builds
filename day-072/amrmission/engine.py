"""Offline AMR dispatch, distance and battery feasibility model. No hardware control."""
from dataclasses import dataclass, asdict
from math import hypot, isfinite
@dataclass(frozen=True)
class Mission:
    mission_id: str
    waypoints: list
    payload_kg: float = 60.0
    speed_mps: float = 1.0
    battery_wh: float = 800.0
    reserve_percent: float = 20.0
    energy_wh_per_m: float = 0.12
    idle_power_w: float = 30.0
    dwell_seconds: float = 15.0
    max_payload_kg: float = 100.0
def evaluate(m: Mission):
    if not isinstance(m.waypoints,list) or len(m.waypoints)<2 or len(m.waypoints)>1000:
        raise ValueError('Require 2-1000 waypoints')
    pairs=[]
    for p in m.waypoints:
        if not isinstance(p,(list,tuple)) or len(p)!=2: raise ValueError('Invalid waypoint')
        x,y=map(float,p)
        if not all(map(isfinite,(x,y))): raise ValueError('Nonfinite waypoint')
        pairs.append((x,y))
    fields=(m.payload_kg,m.speed_mps,m.battery_wh,m.reserve_percent,m.energy_wh_per_m,m.idle_power_w,m.dwell_seconds,m.max_payload_kg)
    if not all(map(isfinite,fields)):raise ValueError('Nonfinite inputs')
    if m.speed_mps<=0 or m.battery_wh<=0 or m.max_payload_kg<=0 or not 0<=m.reserve_percent<100:
        raise ValueError('Invalid platform limits')
    if min(m.payload_kg,m.energy_wh_per_m,m.idle_power_w,m.dwell_seconds)<0:raise ValueError('Negative mission input')
    distances=[hypot(b[0]-a[0],b[1]-a[1]) for a,b in zip(pairs,pairs[1:])]
    distance=sum(distances)
    travel=distance/m.speed_mps
    elapsed=travel+m.dwell_seconds*(len(pairs)-1)
    used=distance*m.energy_wh_per_m+elapsed*m.idle_power_w/3600
    usable=m.battery_wh*(1-m.reserve_percent/100)
    flags=[]
    if m.payload_kg>m.max_payload_kg:flags.append('PAYLOAD_EXCEEDED')
    if used>usable: flags.append('BATTERY_RESERVE_VIOLATION')
    if m.speed_mps>1.944444:flags.append('SPEED_ABOVE_7_KMH_DESIGN_REFERENCE')
    return {'mission_id':m.mission_id,'distance_m':round(distance,3),'travel_seconds':round(travel,3),
            'total_seconds':round(elapsed,3),'energy_wh':round(used,3),'usable_energy_wh':round(usable,3),
            'battery_margin_wh':round(usable-used,3),'segments_m':[round(d,3) for d in distances],
            'flags':flags,'feasible_in_simplified_model':not flags,
            'note':'Illustrative planar straight-line planning only; excludes obstacles, dynamics, localization and real safety.'}
def compare(m: Mission, speeds):
    if not isinstance(speeds,list) or not 1<=len(speeds)<=20:raise ValueError('Invalid speed sweep')
    return [{'speed_mps':v,**{k:r[k] for k in ('distance_m','total_seconds','energy_wh','flags')}}
            for v in speeds for r in [evaluate(Mission(**{**asdict(m),'speed_mps':v}))]]
