"""VoltFleet: discrete EV depot charge scheduling, zero external dependencies."""
from dataclasses import dataclass
import random

@dataclass(frozen=True)
class EV:
    id: str
    battery_kwh: float
    soc: float
    target: float
    departure: int
    power_kw: float
    priority: int
    @property
    def required(self): return (self.target-self.soc)*self.battery_kwh

def scenario(seed=56, size=12):
    if not 1<=size<=80:raise ValueError('fleet size outside 1..80')
    rng=random.Random(seed)
    cars=[EV(f'EV-{i+1:02d}',rng.choice([50,65,75,90]),round(rng.uniform(.15,.45),3),round(rng.uniform(.74,.91),3),rng.randint(7,24),rng.choice([11,22,30]),rng.randint(1,3)) for i in range(size)]
    tariffs=[round(.13+.09*(7<=t<16)+.13*(16<=t<21),2) for t in range(24)]
    return cars,tariffs

def simulate(cars, tariffs, policy='deadline', feeder_kw=65, connectors=4, hours=.5,eff=.92):
    if policy not in ('round_robin','deadline','tariff_aware'):raise ValueError('unknown policy')
    if not cars or len({v.id for v in cars})!=len(cars) or len(tariffs)!=24 or feeder_kw<=0 or connectors<1 or not 0<eff<=1:raise ValueError('invalid charging input')
    if any(not 0<=v.soc<=v.target<=1 or v.departure not in range(1,25) or v.power_kw<=0 or v.battery_kwh<=0 for v in cars):raise ValueError('invalid vehicle')
    rem={v.id:v.required for v in cars};delivered={v.id:0. for v in cars};trace=[];cost=0.;turn=0
    for t in range(24):
        active=[v for v in cars if rem[v.id]>1e-8 and t<v.departure]
        if policy=='round_robin':
            active.sort(key=lambda v:(int(v.id.split('-')[-1])-turn-1)%len(cars));turn=(turn+connectors)%len(cars)
        elif policy=='deadline':active.sort(key=lambda v:(v.departure,-v.priority,v.id))
        else:
            # Illustrative urgency+price heuristic, not an optimal scheduling solver.
            def rank(v):
                needed=rem[v.id]/(min(v.power_kw,feeder_kw)*hours*eff)
                slack=v.departure-t-needed
                lower=any(p<tariffs[t] for p in tariffs[t+1:v.departure])
                return (0 if slack<1.2 else 1,0 if not lower else 1,slack,-v.priority,v.departure)
            active.sort(key=rank)
            # Optional price-aware deferral when a vehicle has substantial time slack.
            def cheaper_later(v):
                future=tariffs[t+1:v.departure]
                need_slots=rem[v.id]/(min(v.power_kw,feeder_kw)*hours*eff)
                return bool(future) and min(future)<=tariffs[t]*.8 and (v.departure-t-need_slots)>=3.5
            active=[v for v in active if not cheaper_later(v)]
        feeder=feeder_kw;used=[]
        for v in active[:connectors]:
            kw=min(v.power_kw,feeder,rem[v.id]/(hours*eff))
            energy=kw*hours*eff;rem[v.id]=max(0,rem[v.id]-energy);delivered[v.id]+=energy;feeder-=kw;cost+=kw*hours*tariffs[t]
            used.append({'id':v.id,'kw':round(kw,2)})
        trace.append({'slot':t,'kw':round(feeder_kw-feeder,2),'tariff':tariffs[t],'cars':used})
    total=sum(v.required for v in cars);unmet=sum(rem.values());ready=sum(rem[v.id]<1e-7 for v in cars)
    penalty=sum(rem[v.id]*v.priority*8 for v in cars)
    return {'policy':policy,'vehicles':len(cars),'ready':ready,'ready_pct':round(100*ready/len(cars),2),'requested_kwh':round(total,3),'delivered_kwh':round(sum(delivered.values()),3),'unmet_kwh':round(unmet,3),'cost':round(cost,2),'penalty':round(penalty,2),'objective':round(cost+penalty,2),'peak_kw':round(max(x['kw'] for x in trace),2),'trace':trace,'outcomes':[{'id':v.id,'departure':v.departure,'priority':v.priority,'unmet_kwh':round(rem[v.id],2)} for v in cars]}

def benchmark(seeds=range(40,52)):
    seeds=list(seeds)
    if not seeds:raise ValueError('seeds required')
    result=[]
    for policy in ('round_robin','deadline','tariff_aware'):
        rows=[simulate(*scenario(seed),policy) for seed in seeds]
        result.append({'policy':policy,'seeds':len(seeds),'mean_ready_pct':round(sum(x['ready_pct'] for x in rows)/len(rows),2),'mean_unmet_kwh':round(sum(x['unmet_kwh'] for x in rows)/len(rows),2),'mean_cost':round(sum(x['cost'] for x in rows)/len(rows),2),'mean_objective':round(sum(x['objective'] for x in rows)/len(rows),2)})
    return result

def report(seed=56):
    cars,tariffs=scenario(seed)
    return {'project':'VoltFleet','seed':seed,'results':{p:simulate(cars,tariffs,p) for p in ('round_robin','deadline','tariff_aware')},'benchmark':benchmark(),'limitations':'Synthetic charge station, illustrative tariffs, simple battery model; not validated savings or hardware-ready scheduling.'}