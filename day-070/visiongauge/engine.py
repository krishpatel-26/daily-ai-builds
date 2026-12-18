"""Affine 2D camera-to-part measurement, using deterministic least squares."""
from math import hypot,isfinite,sqrt
def solve(a,b):
    n=len(b); m=[list(map(float,a[i]))+[float(b[i])] for i in range(n)]
    for k in range(n):
        best=max(range(k,n),key=lambda i:abs(m[i][k]))
        if abs(m[best][k])<1e-10:raise ValueError('Degenerate calibration points')
        m[k],m[best]=m[best],m[k]
        pivot=m[k][k]
        for j in range(k,n+1):m[k][j]/=pivot
        for i in range(n):
            if i==k:continue
            c=m[i][k]
            for j in range(k,n+1):m[i][j]-=c*m[k][j]
    return [m[i][-1] for i in range(n)]
def fit(points):
    """Input points: [{pixel:[u,v],world:[x,y]},...], >=3 noncollinear."""
    if len(points)<3:raise ValueError('At least three correspondences needed')
    if len(points)>10000:raise ValueError('Too many points')
    rows=[]; targets=[]
    for p in points:
        u,v=map(float,p['pixel']);x,y=map(float,p['world'])
        if not all(map(isfinite,(u,v,x,y))):raise ValueError('Nonfinite coordinates')
        rows += [[u,v,1,0,0,0],[0,0,0,u,v,1]]
        targets += [x,y]
    normal=[[sum(row[i]*row[j] for row in rows) for j in range(6)] for i in range(6)]
    rhs=[sum(row[i]*target for row,target in zip(rows,targets)) for i in range(6)]
    params=solve(normal,rhs)
    errors=[]
    for p in points:
        pred=project(params,p['pixel'])
        errors.append(hypot(pred[0]-p['world'][0],pred[1]-p['world'][1]))
    rms=sqrt(sum(e*e for e in errors)/len(errors))
    return {'parameters':[round(a,9) for a in params],'rmse_mm':round(rms,6),
        'max_error_mm':round(max(errors),6),'points':len(points),
        'residuals_mm':[round(e,6) for e in errors],
        'note':'Planar affine fit only; no camera lens calibration, distortion or uncertainty budget.'}
def project(params,pixel):
    if len(params)!=6 or len(pixel)!=2:raise ValueError('Invalid calibration parameters')
    a,b,c,d,e,f=map(float,params);u,v=map(float,pixel)
    if not all(map(isfinite,(a,b,c,d,e,f,u,v))):raise ValueError('Nonfinite coordinates')
    return [round(a*u+b*v+c,6),round(d*u+e*v+f,6)]
def dimension(params,px_a,px_b,target_mm,tolerance_mm):
    if not isfinite(float(target_mm)) or float(tolerance_mm)<0 or not isfinite(float(tolerance_mm)):
        raise ValueError('Invalid target or tolerance')
    a=project(params,px_a);b=project(params,px_b)
    length=hypot(a[0]-b[0],a[1]-b[1]);dev=length-float(target_mm)
    return {'endpoint_a_mm':a,'endpoint_b_mm':b,'measured_mm':round(length,5),
        'target_mm':target_mm,'deviation_mm':round(dev,5),
        'tolerance_mm':tolerance_mm,'within_tolerance':abs(dev)<=float(tolerance_mm)+1e-9,
        'note':'Illustrative metrology calculation; not calibrated inspection or process acceptance.'}
