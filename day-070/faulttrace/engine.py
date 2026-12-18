"""Industrial process-alarm triage from supplied chronological events; no machine access."""
from collections import Counter
ALARM_CATALOG={
 'DOOR_TIMEOUT':('door',3,'Door movement did not complete within configured time'),
 'GRIP_LOST':('grip',5,'Part grip feedback lost'),
 'SPINDLE_NOT_STOPPED':('spindle',5,'Spindle stopped feedback absent'),
 'AIR_PRESSURE_LOW':('air',4,'Low pneumatic pressure reported'),
 'PART_NOT_PRESENT':('part',3,'Part presence not confirmed'),
 'CYCLE_OVERRUN':('cycle',2,'Cycle exceeded configured duration'),
 'SENSOR_DISAGREEMENT':('sensor',4,'Redundant process indications disagree'),
}
def analyze(events,window_s=30):
    if len(events)>20000:raise ValueError('Too many events')
    if window_s<=0:raise ValueError('Window must be positive')
    records=[];anomalies=[];last_time=None
    for i,e in enumerate(events):
        try:
            t=float(e['time_s']);code=str(e['code']).strip();source=str(e['source']).strip()
        except (ValueError,KeyError,TypeError,AttributeError):
            anomalies.append({'event':i,'issue':'MALFORMED_EVENT'});continue
        if not code:anomalies.append({'event':i,'issue':'EMPTY_CODE'});continue
        if last_time is not None and t<last_time:
            anomalies.append({'event':i,'issue':'OUT_OF_ORDER_TIME'})
        last_time=t
        category,severity,description=ALARM_CATALOG.get(code,('unknown',1,'Unrecognized alarm code'))
        if category=='unknown':anomalies.append({'event':i,'issue':'UNKNOWN_ALARM_CODE','code':code})
        if not source:anomalies.append({'event':i,'issue':'MISSING_EVIDENCE_SOURCE'})
        records.append({'time_s':t,'code':code,'source':source,'category':category,
            'severity':severity,'description':description})
    # Group alarms into observation windows; do not claim actual physical causality.
    groups=[]
    for row in sorted(records,key=lambda x:x['time_s']):
        if not groups or row['time_s']-groups[-1]['last_time']>window_s:
            groups.append({'start_time':row['time_s'],'last_time':row['time_s'],'events':[]})
        groups[-1]['events'].append(row);groups[-1]['last_time']=row['time_s']
    incidents=[]
    for g in groups:
        freq=Counter(e['code'] for e in g['events'])
        ranked=sorted(g['events'],key=lambda x:(-x['severity'],-freq[x['code']],x['time_s'],x['code']))
        suggestions=[];seen=set()
        for r in ranked:
            if r['code'] in seen:continue
            seen.add(r['code'])
            suggestions.append({'code':r['code'],'evidence_source':r['source'],
                'priority_score':r['severity']*10+freq[r['code']],
                'description':r['description']})
        incidents.append({'start_time_s':g['start_time'],'end_time_s':g['last_time'],
            'alarms':len(g['events']),'candidate_causes':suggestions,
            'note':'Ranked observed symptoms only; independent engineering diagnosis needed.'})
    return {'processed_events':len(records),'input_events':len(events),'issues':anomalies,
        'incidents':incidents,'alarm_counts':dict(Counter(r['code'] for r in records)),
        'limitations':'No physical root-cause proof, PLC integration, safety logic, or live alarms.'}
def quality(report):
    return {'events_with_source':sum(1 for g in report['incidents'] for e in g['candidate_causes'] if e['evidence_source']),
        'issues_flagged':len(report['issues']),'incidents':len(report['incidents'])}
