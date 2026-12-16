"""Finite-buffer, two-stage production simulation. Deterministic, not a PLC controller."""
from dataclasses import dataclass,asdict
from math import isfinite
@dataclass(frozen=True)
class Line:
    arrivals: int=30
    arrival_interval_s: float=24
    upstream_cycle_s: float=18
    downstream_cycle_s: float=30
    buffer_capacity: int=3
    warmup_s: float=0.0

def simulate(line:Line)->dict:
    vals=(line.arrival_interval_s,line.upstream_cycle_s,line.downstream_cycle_s,line.warmup_s)
    if not all(isfinite(v) for v in vals):raise ValueError('Nonfinite times')
    if line.arrivals<0 or line.arrivals>10000 or line.buffer_capacity<0 or line.buffer_capacity>10000:
        raise ValueError('Invalid item count or buffer capacity')
    if min(vals[:3])<=0 or line.warmup_s<0:raise ValueError('Times must be positive; warmup nonnegative')
    # Each part arrives independently at a fixed interval. Upstream completion may
    # be blocked until downstream starts a transfer or buffer space frees.
    upstream_ready=line.warmup_s; downstream_ready=line.warmup_s
    waiting=[]; events=[]; blocked=0.; source_wait=0.; finish_times=[]
    for i in range(line.arrivals):
        arrival=line.warmup_s+i*line.arrival_interval_s
        u_start=max(arrival,upstream_ready)
        source_wait+=u_start-arrival
        u_finish=u_start+line.upstream_cycle_s
        # The downstream stage processes buffer arrivals FIFO.
        # For zero capacity, direct handoff waits until downstream becomes free.
        if line.buffer_capacity==0:
            handoff=max(u_finish,downstream_ready)
            blocked+=handoff-u_finish
            d_start=handoff
            d_finish=d_start+line.downstream_cycle_s
            upstream_ready=handoff
            downstream_ready=d_finish
        else:
            # Buffer occupancy at upstream completion is determined by downstream
            # start times of previous parts. If full, hold upstream completion until
            # the next downstream start frees a buffer position.
            outstanding=[s for s in waiting if s>u_finish]
            if len(outstanding)>=line.buffer_capacity:
                handoff=min(outstanding)
                blocked+=handoff-u_finish
            else:handoff=u_finish
            d_start=max(handoff,downstream_ready)
            d_finish=d_start+line.downstream_cycle_s
            waiting.append(d_start)
            upstream_ready=handoff
            downstream_ready=d_finish
        finish_times.append(d_finish)
        events.append({'part':i+1,'arrival_s':round(arrival,3),'upstream_start_s':round(u_start,3),
          'upstream_done_s':round(u_finish,3),'handoff_s':round(handoff,3),
          'downstream_start_s':round(d_start,3),'completed_s':round(d_finish,3)})
    total_time=max(finish_times,default=line.warmup_s)-line.warmup_s
    return {'parameters':asdict(line),'parts_completed':len(finish_times),'elapsed_s':round(total_time,3),
      'throughput_parts_h':round(3600*len(finish_times)/total_time,3) if total_time else 0,
      'upstream_blocked_s':round(blocked,3),'arrival_queue_wait_s':round(source_wait,3),
      'mean_flow_time_s':round(sum(e['completed_s']-e['arrival_s'] for e in events)/len(events),3) if events else 0,
      'events':events,
      'note':'Simplified deterministic two-stage line with no breakdowns, defects, or machine safety model.'}

def compare(line:Line,capacities:list[int])->list[dict]:
    if len(capacities)>25:raise ValueError('Too many scenarios')
    return [{'capacity':cap,**{k:v for k,v in simulate(Line(**{**asdict(line),'buffer_capacity':cap})).items()
      if k in ('parts_completed','elapsed_s','throughput_parts_h','upstream_blocked_s','mean_flow_time_s')}} for cap in capacities]
