from .kinematics import forward
def segment_distance(p,q,c):
 dx=q[0]-p[0];dy=q[1]-p[1];den=dx*dx+dy*dy
 t=max(0,min(1,((c[0]-p[0])*dx+(c[1]-p[1])*dy)/den)) if den else 0
 return ((p[0]+t*dx-c[0])**2+(p[1]+t*dy-c[1])**2)**.5
def collides(q,obstacles,margin=.03):
 e,t=forward(q)
 for x,y,r in obstacles:
  if r<0:raise ValueError('negative obstacle radius')
  if min(segment_distance((0,0),e,(x,y)),segment_distance(e,t,(x,y)))<=r+margin:return True
 return False
