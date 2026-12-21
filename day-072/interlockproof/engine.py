"""Process sequence trace auditor. It is NOT safety-rated and cannot command a robot."""
from collections import Counter
REQUIRED=('machine_cycle_done','spindle_stopped','door_open','grip_confirmed','chuck_released','robot_clear')
def inspect(events, max_gap_s=10):
    if not isinstance(events,list) or len(events)>10000:raise ValueError('Invalid events')
    if max_gap_s<=0:raise ValueError('Invalid gap threshold')
    state={};issues=[];previous=None;normalized=[]
    for idx,event in enumerate(events):
        try:
            t=float(event['time_s']);signal=str(event['signal']);value=event['value']
            if type(value) is not bool or not signal:raise ValueError()
        except (ValueError,TypeError,KeyError):
            issues.append({'event':idx,'code':'MALFORMED_EVENT'});continue
        if previous is not None:
            if t<previous:issues.append({'event':idx,'code':'OUT_OF_ORDER'})
            elif t-previous>max_gap_s:issues.append({'event':idx,'code':'TIMING_GAP'})
        previous=t;state[signal]=value
        if signal=='unclamp_request' and value is True:
            missing=[x for x in ('machine_cycle_done','spindle_stopped','door_open','grip_confirmed') if state.get(x) is not True]
            if missing:issues.append({'event':idx,'code':'UNCLAMP_PRECONDITION_FAILED','missing':missing})
        if signal=='cycle_start_request' and value is True:
            missing=[x for x in ('robot_clear','chuck_released') if state.get(x) is not True]
            if missing:issues.append({'event':idx,'code':'START_PRECONDITION_FAILED','missing':missing})
        normalized.append({'time_s':t,'signal':signal,'value':value})
    return {'events_received':len(events),'events_parsed':len(normalized),'issues':issues,
        'counts':dict(Counter(x['code'] for x in issues)),
        'passes_selected_process_rules':len(issues)==0,
        'limitations':'Not safety-rated; checks a small subset of process sequencing, not a protective function.'}
def audit_mapping(rows):
    if not isinstance(rows,list):raise ValueError('Expected list')
    names=Counter(str(x.get('signal','')) for x in rows)
    addresses=Counter(str(x.get('address','')) for x in rows if x.get('address'))
    issues=[]
    for idx,row in enumerate(rows):
        if not row.get('signal'):issues.append({'row':idx,'code':'EMPTY_SIGNAL'})
        if not row.get('address'):issues.append({'row':idx,'code':'EMPTY_ADDRESS'})
        if not row.get('source'):issues.append({'row':idx,'code':'MISSING_PROVENANCE'})
    for signal,n in names.items():
        if n>1:issues.append({'signal':signal,'code':'DUPLICATE_SIGNAL'})
    for address,n in addresses.items():
        if n>1:issues.append({'address':address,'code':'DUPLICATE_ADDRESS'})
    return {'mapped_signals':len(rows),'issues':issues,'requires_review':bool(issues)}
