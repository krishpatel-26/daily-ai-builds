"""A small stochastic single-machine, time-of-use energy-aware scheduler."""
from dataclasses import dataclass,asdict
import random

@dataclass(frozen=True)
class Job:
 id:str;duration:int;due:int;energy_kw:float;priority:int;release:int=0

def scenario(seed=57,count=14):
 if count<1 or count>120:raise ValueError('invalid job count')
 rng=random.Random(seed)
 jobs=[Job(f'ORDER-{i+1:02d}',rng.randint(2,6),rng.randint(24,70),rng.randint(3,11),rng.randint(1,3),rng.randint(0,12)) for i in range(count)]
 prices=[.12 if t<16 else .32 if t<36 else .19 for t in range(96)]
 outages=set(range(28,34))|({rng.randint(48,68)} if rng.random()<.8 else set())
 return jobs,prices,outages

def schedule(jobs,prices,outages,policy='edd',horizon=96):
 if policy not in ('fifo','edd','energy_aware'):raise ValueError('unknown policy')
 if len({j.id for j in jobs})!=len(jobs) or horizon<1 or len(prices)<horizon:raise ValueError('invalid scenario')
 remaining={j.id:j.duration for j in jobs};start={j.id:None for j in jobs};finish={};running=None;records=[];cost=0.;energy=0.
 for t in range(horizon):
  available=[j for j in jobs if remaining[j.id]>0 and j.release<=t]
  if t in outages:
   records.append({'tick':t,'job':None,'state':'outage','tariff':prices[t]});continue
  if running and remaining[running.id]>0 and running.release<=t:
   chosen=running
  elif available:
   if policy=='fifo':chosen=min(available,key=lambda j:(j.release,j.id))
   elif policy=='edd':chosen=min(available,key=lambda j:(j.due,-j.priority,j.id))
   else:
    # Price-aware choice: avoid initiating a low-urgency job in expensive slots.
    eligible=[j for j in available if not (prices[t]>=.3 and (j.due-t-j.duration)>8)]
    chosen=min(eligible,key=lambda j:((j.due-t-j.duration),-j.priority,j.id)) if eligible else None
   running=chosen
  else:chosen=None;running=None
  if chosen is not None:
   if start[chosen.id] is None:start[chosen.id]=t
   remaining[chosen.id]-=1
   electricity=chosen.energy_kw/60
   energy+=electricity;cost+=electricity*prices[t]
   if remaining[chosen.id]==0:finish[chosen.id]=t+1;running=None
  records.append({'tick':t,'job':chosen.id if chosen else None,'state':'running' if chosen else 'idle','tariff':prices[t]})
 tardiness=sum(max(0,finish[j.id]-j.due)*j.priority for j in jobs if j.id in finish)
 incomplete=[j for j in jobs if j.id not in finish]
 # Synthetic penalty for unfinished work, not a standard objective.
 penalty=tardiness*4+sum(j.priority*50 for j in incomplete)
 return {'policy':policy,'orders':len(jobs),'completed':len(finish),'incomplete':len(incomplete),'weighted_tardiness':tardiness,'energy_kwh':round(energy,3),'electricity_cost':round(cost,3),'objective':round(cost+penalty,3),'schedule':records,'outage_minutes':len([t for t in outages if t<horizon]),'finish_times':finish}

def benchmark(seeds=range(57,69)):
 table=[]
 for policy in ('fifo','edd','energy_aware'):
  rows=[schedule(*scenario(s),policy=policy) for s in seeds]
  table.append({'policy':policy,'seeds':len(rows),'mean_completed':round(sum(r['completed'] for r in rows)/len(rows),2),'mean_tardiness':round(sum(r['weighted_tardiness'] for r in rows)/len(rows),2),'mean_cost':round(sum(r['electricity_cost'] for r in rows)/len(rows),3),'mean_objective':round(sum(r['objective'] for r in rows)/len(rows),2)})
 return table

def report(seed=57):
 jobs,prices,outages=scenario(seed)
 return {'project':'ShiftOpt','seed':seed,'jobs':[asdict(j) for j in jobs],'outages':sorted(outages),'strategies':{p:schedule(jobs,prices,outages,p) for p in ('fifo','edd','energy_aware')},'benchmark':benchmark(),'limitations':'Simplified synthetic single-machine job scheduling; no factory deployment or cost savings claims.'}
