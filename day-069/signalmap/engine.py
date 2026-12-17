"""Evidence-based audit of process I/O names, directions and handshake traces."""
from collections import Counter
from dataclasses import dataclass,asdict

@dataclass(frozen=True)
class Signal:
    name:str
    direction:str
    address:str
    description:str=''
    source:str=''

REQUIRED={'cycle_done','spindle_stopped','tool_clear','robot_clear','door_open','part_gripped','machine_ready'}
def validate_map(signals:list[Signal])->dict:
    names=Counter(s.name for s in signals)
    addresses=Counter(s.address for s in signals if s.address.strip())
    problems=[]
    for i,s in enumerate(signals):
        if not s.name.strip(): problems.append({'row':i,'problem':'EMPTY_NAME'})
        if s.direction not in ('ROBOT_TO_PLC','PLC_TO_ROBOT','INTERNAL'):
            problems.append({'row':i,'problem':'INVALID_DIRECTION'})
        if not s.address.strip(): problems.append({'row':i,'problem':'MISSING_ADDRESS'})
        if not s.source.strip(): problems.append({'row':i,'problem':'UNCITED_SIGNAL'})
    for name,n in names.items():
        if n>1: problems.append({'signal':name,'problem':'DUPLICATE_NAME'})
    for addr,n in addresses.items():
        if n>1: problems.append({'address':addr,'problem':'DUPLICATE_ADDRESS'})
    missing=sorted(REQUIRED-set(names))
    return {'signal_count':len(signals),'issues':problems,'missing_required':missing,
            'review_required':bool(problems or missing)}

def audit_trace(events:list[dict])->dict:
    """Checks normal-process ordering and freshness; does not control equipment."""
    active={}; issues=[]; prior_time=None
    for i,e in enumerate(events):
        try:
            t=float(e['time_s']);name=str(e['signal']);value=e['value']
        except (KeyError,ValueError,TypeError):
            issues.append({'event':i,'issue':'MALFORMED_EVENT'});continue
        if prior_time is not None and t<prior_time:
            issues.append({'event':i,'issue':'TIME_ORDER_VIOLATION'})
        prior_time=t
        if type(value) is not bool: issues.append({'event':i,'issue':'NON_BOOLEAN_STATE'})
        active[name]=value
        if name=='unclamp_request' and value is True:
            required=('cycle_done','spindle_stopped','tool_clear','door_open','part_gripped')
            missing=[k for k in required if active.get(k) is not True]
            if missing: issues.append({'event':i,'issue':'UNCLAMP_PRECONDITIONS_MISSING','signals':missing})
        if name=='cycle_start_request' and value is True:
            required=('robot_clear','machine_ready')
            missing=[k for k in required if active.get(k) is not True]
            if missing: issues.append({'event':i,'issue':'START_PRECONDITIONS_MISSING','signals':missing})
    return {'events':len(events),'issues':issues,'passes_process_rules':not issues,
            'note':'Simulation checks only; no timeout, safety-PLC, or certified industrial interlocks.'}
