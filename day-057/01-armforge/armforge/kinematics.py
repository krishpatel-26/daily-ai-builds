from math import atan2, cos, sin, pi, sqrt
L1,L2=1.,.8
def wrap(q):return (q+pi)%(2*pi)-pi
def forward(q):
 a,b=q;e=(L1*cos(a),L1*sin(a));return e,(e[0]+L2*cos(a+b),e[1]+L2*sin(a+b))
def inverse(target):
 x,y=target;c=(x*x+y*y-L1*L1-L2*L2)/(2*L1*L2)
 if not -1-1e-9<=c<=1+1e-9:return []
 c=max(-1,min(1,c));s=sqrt(max(0,1-c*c));out=[]
 for v in (atan2(s,c),atan2(-s,c)):
  u=atan2(y,x)-atan2(L2*sin(v),L1+L2*cos(v));q=(wrap(u),wrap(v))
  if q not in out:out.append(q)
 return out
def distance(a,b):return sum(abs(wrap(x-y)) for x,y in zip(a,b))
