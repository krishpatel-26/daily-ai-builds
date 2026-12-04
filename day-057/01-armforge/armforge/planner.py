import heapq
from math import pi
from .kinematics import distance,wrap,inverse
from .collision import collides
N=40
def cell(q):return tuple(int(round((wrap(v)+pi)*N/(2*pi)))%N for v in q)
def angle(c):return tuple(-pi+2*pi*v/N for v in c)
def valid_edge(a,b,obstacles,segments=5):
 delta=[wrap(b[i]-a[i]) for i in (0,1)]
 return all(not collides(tuple(wrap(a[i]+delta[i]*k/segments) for i in (0,1)),obstacles) for k in range(segments+1))
def astar(start,end,obstacles):
 st,goal=cell(start),cell(end)
 if collides(start,obstacles) or collides(end,obstacles):return None
 if not valid_edge(start,angle(st),obstacles) or not valid_edge(angle(goal),end,obstacles):return None
 if st==goal:return [start,end]
 h=lambda c:distance(angle(c),angle(goal))
 q=[(h(st),0,st)];cost={st:0};prev={};seen=set()
 while q:
  _,g,p=heapq.heappop(q)
  if p in seen:continue
  seen.add(p)
  if p==goal:
   path=[p]
   while p in prev:p=prev[p];path.append(p)
   path=[start]+[angle(c) for c in path[::-1]]+[end]
   return path if all(valid_edge(a,b,obstacles) for a,b in zip(path,path[1:])) else None
  for axis in (0,1):
   for delta in (-1,1):
    t=list(p);t[axis]=(t[axis]+delta)%N;t=tuple(t)
    if t in seen or not valid_edge(angle(p),angle(t),obstacles):continue
    ng=g+distance(angle(p),angle(t))
    if ng<cost.get(t,float('inf')):
     cost[t]=ng;prev[t]=p;heapq.heappush(q,(ng+h(t),ng,t))
 return None
def plan(start,target,obstacles):
 choices=[]
 for goal in inverse(target):
  route=astar(start,goal,obstacles)
  if route:choices.append((sum(distance(a,b) for a,b in zip(route,route[1:])),route))
 return min(choices,key=lambda x:x[0])[1] if choices else None
