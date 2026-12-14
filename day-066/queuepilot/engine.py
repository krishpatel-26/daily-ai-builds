"""Deterministic multi-robot dispatch with task prerequisites and resource exclusion."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Job:
    id: str
    duration: int
    machine: str
    ready_at: int = 0
    priority: int = 1
    requires: tuple = ()

def dispatch(jobs: list[Job], robots: int = 2, policy: str = 'priority') -> dict:
    """Non-preemptive scheduling; offline heuristic, not live machine control."""
    if robots < 1 or robots > 64: raise ValueError('robots must be in 1..64')
    if policy not in {'priority', 'fifo'}: raise ValueError('unknown policy')
    ids=[j.id for j in jobs]
    if len(ids)!=len(set(ids)): raise ValueError('duplicate job ID')
    for j in jobs:
        if not j.id or not j.machine or j.duration<=0 or j.ready_at<0: raise ValueError('invalid job data')
        if any(d not in ids for d in j.requires): raise ValueError('missing prerequisite')
        if j.id in j.requires: raise ValueError('self-dependency')
    remaining={j.id:j for j in jobs}; ends={}; machine_end={}; robot_end=[0]*robots; schedule=[]
    while remaining:
        feasible=[j for j in remaining.values() if all(k in ends for k in j.requires)]
        if not feasible: raise ValueError('cyclic dependency')
        if policy=='priority': feasible.sort(key=lambda j:(-j.priority,j.ready_at,j.id))
        else: feasible.sort(key=lambda j:(j.ready_at,j.id))
        j=feasible[0]
        choice=min(range(robots),key=lambda r:(max(j.ready_at,robot_end[r],machine_end.get(j.machine,0),*(ends[k] for k in j.requires)),r))
        start=max([j.ready_at,robot_end[choice],machine_end.get(j.machine,0)]+[ends[k] for k in j.requires])
        end=start+j.duration
        robot_end[choice]=machine_end[j.machine]=ends[j.id]=end
        schedule.append({'job':j.id,'robot':choice+1,'machine':j.machine,'start':start,'end':end,'priority':j.priority})
        del remaining[j.id]
    makespan=max(ends.values(),default=0); busy=sum(j.duration for j in jobs)
    return {'policy':policy,'robots':robots,'makespan':makespan,
        'robot_utilization':round(busy/(robots*makespan),4) if makespan else 0,
        'schedule':schedule,'jobs_completed':len(schedule)}

def compare(jobs: list[Job], robots: int=2) -> dict:
    a=dispatch(jobs,robots,'priority'); b=dispatch(jobs,robots,'fifo')
    return {'priority':a,'fifo':b,'makespan_difference_fifo_minus_priority':b['makespan']-a['makespan']}

def validate_no_overlaps(plan: dict) -> bool:
    tasks=plan['schedule']
    for i,a in enumerate(tasks):
        for b in tasks[i+1:]:
            if a['start']<b['end'] and b['start']<a['end'] and (a['robot']==b['robot'] or a['machine']==b['machine']): return False
    return True
