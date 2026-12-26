"""Deterministic serial-cell discrete-event approximation."""
from __future__ import annotations
import json, sys

def simulate(config):
    stations=config["stations"]; units=int(config.get("units",100)); shift=float(config.get("shift_seconds",28800))
    if units<1 or shift<=0 or not stations: raise ValueError("positive units/shift and stations required")
    names=set(); total=0.0; rows=[]
    for s in stations:
        name=s["name"]; cycle=float(s["cycle_seconds"]); downtime=float(s.get("downtime_fraction",0))
        if name in names or cycle<=0 or not 0<=downtime<1: raise ValueError("unique names, positive cycle, downtime in [0,1)")
        names.add(name); effective=cycle/(1-downtime); total+=effective
        rows.append({"station":name,"nominal_cycle_s":cycle,"effective_cycle_s":effective,
                     "utilization_at_line_rate":None})
    bottleneck=max(rows,key=lambda x:x["effective_cycle_s"])
    rate=1/bottleneck["effective_cycle_s"]
    for r in rows: r["utilization_at_line_rate"]=round(r["effective_cycle_s"]*rate,4)
    theoretical=rate*shift
    completed=min(units,int(theoretical))
    return {"units_requested":units,"shift_seconds":shift,"bottleneck":bottleneck["station"],
            "bottleneck_cycle_seconds":bottleneck["effective_cycle_s"],
            "theoretical_capacity_units":int(theoretical),"planned_units":completed,
            "capacity_utilization":round(completed/theoretical,4) if theoretical else 0,
            "stations":rows,
            "scope":"Steady-state serial line; excludes finite buffers, blocking/starving, parallel machines and sequence-dependent setup."}

def load(path):
    with open(path,encoding="utf-8") as f: return simulate(json.load(f))
if __name__=="__main__":
    if len(sys.argv)!=2: raise SystemExit("usage: python cellflow.py config.json")
    print(json.dumps(load(sys.argv[1]),indent=2))
