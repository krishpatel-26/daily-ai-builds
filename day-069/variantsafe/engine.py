"""Variant verification and decision policy, simulated only, never a safety controller."""
from dataclasses import dataclass, asdict

@dataclass(frozen=True)
class Observation:
    selected_mode: str
    bracket_detected: bool | None
    sensor_healthy: bool
    part_present: bool
    confidence: float=1.0

MODES={'EV','NON_EV'}
def assess(obs:Observation,policy:str='cross_check')->dict:
    if obs.selected_mode not in MODES: raise ValueError('Unknown selected mode')
    if policy not in {'ev_guard','cross_check','auto_proposal'}: raise ValueError('Unknown policy')
    if not 0<=obs.confidence<=1: raise ValueError('Invalid confidence')
    flags=[]
    if not obs.part_present: flags.append('NO_PART_PRESENT')
    if not obs.sensor_healthy: flags.append('SENSOR_UNHEALTHY')
    if obs.bracket_detected is None: flags.append('UNKNOWN_VARIANT')
    if obs.confidence<0.85: flags.append('LOW_CONFIDENCE')
    sensed='NON_EV' if obs.bracket_detected is True else ('EV' if obs.bracket_detected is False else None)
    mismatch=sensed is not None and obs.selected_mode != sensed
    if policy=='ev_guard':
        if obs.selected_mode=='EV' and obs.bracket_detected is True: flags.append('BRACKET_IN_EV_MODE')
    elif policy=='cross_check' and mismatch: flags.append('SWITCH_SENSOR_DISAGREEMENT')
    elif policy=='auto_proposal' and mismatch: flags.append('MANUAL_SELECTION_DIFFERS_FROM_PROPOSED')
    # Even an 'auto' proposal is not authorization to switch a robot path.
    proceed=not flags
    return {'input':asdict(obs),'policy':policy,'sensed_variant':sensed,
            'switch_mismatch':mismatch,'allowed_in_simulation':proceed,
            'decision':'REVIEW_REQUIRED' if flags else 'CONSISTENT',
            'issues':flags,'proposed_path':sensed if policy=='auto_proposal' else obs.selected_mode,
            'disclaimer':'Normal-process quality gate only; independent safety-rated safeguards are mandatory.'}

def evaluate_batch(observations:list[Observation],policy='cross_check')->dict:
    if len(observations)>10000: raise ValueError('Too many observations')
    results=[assess(o,policy) for o in observations]
    return {'total':len(results),'review_required':sum(x['decision']=='REVIEW_REQUIRED' for x in results),
            'consistent':sum(x['decision']=='CONSISTENT' for x in results),'results':results}
