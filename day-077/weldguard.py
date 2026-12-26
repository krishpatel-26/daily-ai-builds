"""Explainable streaming process monitor; standard library only."""
from __future__ import annotations
import csv, json, math, statistics, sys
from collections import deque
from dataclasses import asdict, dataclass

@dataclass
class Event:
    row: int
    signal: str
    value: float
    severity: str
    reasons: list[str]

class RobustMonitor:
    def __init__(self, window=25, warmup=8, z_limit=4.5, persistence=2, limits=None):
        if window < 3 or warmup < 3 or warmup >= window:
            raise ValueError("require 3 <= warmup < window")
        if z_limit <= 0 or persistence < 1:
            raise ValueError("z_limit and persistence must be positive")
        self.window, self.warmup, self.z_limit, self.persistence = window,warmup,z_limit,persistence
        self.limits = limits or {}
        self.history, self.streak = {}, {}

    def update(self, row, values):
        events=[]
        for name, raw in values.items():
            try: value=float(raw)
            except (TypeError,ValueError): continue
            if not math.isfinite(value): continue
            hist=self.history.setdefault(name,deque(maxlen=self.window))
            reasons=[]
            if name in self.limits:
                lo,hi=self.limits[name]
                if value < lo or value > hi: reasons.append("engineering_limit")
            if len(hist) >= self.warmup:
                med=statistics.median(hist)
                mad=statistics.median(abs(x-med) for x in hist)
                scale=1.4826*mad
                if scale > 1e-12 and abs(value-med)/scale > self.z_limit:
                    reasons.append("robust_deviation")
            self.streak[name]=self.streak.get(name,0)+1 if reasons else 0
            if reasons and (self.streak[name] >= self.persistence or "engineering_limit" in reasons):
                severity="critical" if "engineering_limit" in reasons else "warning"
                events.append(Event(row,name,value,severity,reasons))
            hist.append(value)
        return events

def analyze(path):
    events=[]; rows=0
    with open(path,newline="",encoding="utf-8") as f:
        reader=csv.DictReader(f)
        if not reader.fieldnames or "timestamp" not in reader.fieldnames:
            raise ValueError("CSV requires timestamp column")
        monitor=RobustMonitor(limits={"weld_current_a":(80,260),"weld_time_ms":(100,1800)})
        for rows,record in enumerate(reader,1):
            events.extend(monitor.update(rows,{k:v for k,v in record.items() if k!="timestamp"}))
    return {"rows":rows,"events":[asdict(e) for e in events],
            "event_count":len(events),"note":"Advisory statistical flags; not weld-quality certification."}

if __name__=="__main__":
    if len(sys.argv)!=2: raise SystemExit("usage: python weldguard.py telemetry.csv")
    print(json.dumps(analyze(sys.argv[1]),indent=2))
