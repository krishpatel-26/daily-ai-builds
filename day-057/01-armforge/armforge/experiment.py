import random
from .kinematics import inverse,wrap,distance
from .collision import collides
from .planner import plan,valid_edge
BASE=(-1.3,1.7)
OBSTACLES=[(.72,.2,.15),(.18,.97,.12)]
TARGETS=[(1.1,.4),(.6,1.1),(1.2,-.25),(.15,1.5),(.85,.7)]
def direct(start,end,obstacles):
 delta=[wrap(end[i]-start[i]) for i in (0,1)]
 return all(not collides(tuple(wrap(start[i]+delta[i]*k/80) for i in (0,1)),obstacles) for k in range(81))
def run(seed=57):
 tasks=TARGETS[:];random.Random(seed).shuffle(tasks);items=[]
 for i,t in enumerate(tasks):
  goals=inverse(t);naive=bool(goals) and direct(BASE,goals[0],OBSTACLES)
  path=plan(BASE,t,OBSTACLES)
  items.append({'id':f'TASK-{i+1:02d}','target':list(t),'direct_safe':naive,'planned':path is not None,'length_rad':round(sum(distance(a,b) for a,b in zip(path,path[1:])),3) if path else None,'trajectory':[[round(z,5) for z in p] for p in path] if path else []})
 return {'project':'ArmForge','seed':seed,'base':list(BASE),'obstacles':OBSTACLES,'tasks':items,'metrics':{'attempts':len(items),'planned':sum(t['planned'] for t in items),'direct_safe':sum(t['direct_safe'] for t in items)},'limitations':'2D simulation only; no robot dynamics or hardware safety validation'}
def benchmark(seeds=range(57,65)):
 results=[run(s)['metrics'] for s in seeds]
 return {'attempts':sum(x['attempts'] for x in results),'planned':sum(x['planned'] for x in results),'direct_safe':sum(x['direct_safe'] for x in results),'independent_geometries':1}
