"""FusionGuard: educational 1D GPS, wheel-odometry, IMU fusion with innovation gating."""
import math, random

def simulate_sensors(seed=56,steps=240,dt=.2):
    if not 5<=steps<=5000 or not 0<dt<=2:raise ValueError('invalid simulation horizon')
    rng=random.Random(seed);x=0.;v=2.;rows=[]
    for t in range(steps):
        a=.23*math.sin(t*.042)-.09*math.cos(t*.023)
        v+=a*dt;x+=v*dt
        wheel=v+.055+rng.gauss(0,.12)
        imu=a+.035+rng.gauss(0,.12)
        gps=None
        if t%5==0 and rng.random()>.25:
            gps=x+rng.gauss(0,.6)
            if t>15 and rng.random()<.12:gps+=rng.choice([-1,1])*rng.uniform(10,22)
        rows.append({'t':t,'truth_x':x,'truth_v':v,'wheel':wheel,'accel':imu,'gps':gps})
    return rows

class Kalman1D:
    def __init__(self,gate=True):
        self.x=0.;self.v=2.;self.p00=4.;self.p01=0.;self.p11=1.;self.gate=gate
        self.accepted=0;self.rejected=0;self.missing=0
    def predict(self,a,dt):
        self.x+=self.v*dt+.5*a*dt*dt;self.v+=a*dt
        p00=self.p00+2*dt*self.p01+dt*dt*self.p11+.025*dt
        p01=self.p01+dt*self.p11
        p11=self.p11+.07*dt
        self.p00,self.p01,self.p11=p00,p01,p11
    def update(self,z,is_gps=False):
        # Scalar measurement: GPS position (H=[1,0]), wheel velocity (H=[0,1]).
        r=.36 if is_gps else .035
        residual=z-(self.x if is_gps else self.v)
        s=(self.p00 if is_gps else self.p11)+r
        if is_gps and self.gate and residual*residual/s>9:
            self.rejected+=1;return False
        if is_gps:
            k0=self.p00/s;k1=self.p01/s
            p00=(1-k0)*self.p00;p01=(1-k0)*self.p01;p11=self.p11-k1*self.p01
        else:
            k0=self.p01/s;k1=self.p11/s
            p00=self.p00-k0*self.p01;p01=self.p01-k0*self.p11;p11=(1-k1)*self.p11
        self.x+=k0*residual;self.v+=k1*residual
        self.p00=max(p00,1e-10);self.p01=p01;self.p11=max(p11,1e-10)
        if is_gps:self.accepted+=1
        return True

def evaluate(rows,gate=True,dt=.2):
    filt=Kalman1D(gate=gate);dead_x=0.;prev_wheel=2.;trace=[]
    for r in rows:
        filt.predict(r['accel'],dt)
        filt.update(r['wheel'])
        if r['gps'] is None:filt.missing+=1
        else:filt.update(r['gps'],is_gps=True)
        dead_x+=r['wheel']*dt
        trace.append({'t':r['t'],'truth_x':round(r['truth_x'],3),'fused_x':round(filt.x,3),'dead_reckon_x':round(dead_x,3),'gps':None if r['gps'] is None else round(r['gps'],3),'uncertainty':round(math.sqrt(filt.p00),3)})
    errors=[abs(x['fused_x']-x['truth_x']) for x in trace]
    dead_errors=[abs(x['dead_reckon_x']-x['truth_x']) for x in trace]
    sorted_errors=sorted(errors)
    return {'gate':gate,'mae_m':round(sum(errors)/len(errors),3),'p95_m':round(sorted_errors[int(.95*(len(errors)-1))],3),'dead_reckon_mae_m':round(sum(dead_errors)/len(dead_errors),3),'accepted_gps':filt.accepted,'rejected_gps':filt.rejected,'missing_gps':filt.missing,'trace':trace}

def benchmark(seeds=range(30,42)):
    seeds=list(seeds)
    if not seeds:raise ValueError('seeds required')
    out=[]
    for name,gate in [('ungated_fusion',False),('innovation_gated',True)]:
        vals=[evaluate(simulate_sensors(s),gate) for s in seeds]
        out.append({'method':name,'seeds':len(seeds),'mean_mae_m':round(sum(v['mae_m'] for v in vals)/len(vals),3),'mean_p95_m':round(sum(v['p95_m'] for v in vals)/len(vals),3),'mean_rejected_gps':round(sum(v['rejected_gps'] for v in vals)/len(vals),2)})
    dead=[evaluate(simulate_sensors(s))['dead_reckon_mae_m'] for s in seeds]
    out.insert(0,{'method':'wheel_dead_reckoning','seeds':len(seeds),'mean_mae_m':round(sum(dead)/len(dead),3),'mean_p95_m':None,'mean_rejected_gps':0})
    return out

def report(seed=56):
    rows=simulate_sensors(seed)
    return {'project':'FusionGuard','seed':seed,'default':evaluate(rows,True),'no_gate':evaluate(rows,False),'benchmark':benchmark(),'limitations':'One-dimensional synthetic sensor fusion; no ROS 2, camera, LiDAR, real robot hardware or validated safety guarantees.'}