"""Original, silent 3-D scientific visualizations. Requires numpy, Pillow, ffmpeg.

Collider: synthetic kinematically allowed pp -> pp + n(pi+ pi-) events,
not a generator of hadron-collision cross sections or detector data.
Induction: ideal point dipole, thin circular turns, lumped RL circuit.
Physical time is slowed for display; bloom, trails and camera are stylistic.
"""
from pathlib import Path
import math
import subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

W,H,FPS=1100,550,24
ROOT=Path(__file__).resolve().parents[1]/'public'/'animations'
ROOT.mkdir(parents=True,exist_ok=True)
BG=(9,7,13)
PURPLE=(168,103,221)
COPPER=(234,121,80)
AMBER=(244,185,105)
CREAM=(255,227,197)
M_PROTON=.9382720813
M_PION=.13957039
B=3.8
K=.299792458  # GeV/(T m); use ct in metres and c=1 for four-momenta
MU0=4*math.pi*1e-7

def unit(a):
    a=np.asarray(a,float)
    return a/np.linalg.norm(a,axis=-1,keepdims=True)

def rgb(c,s=1):
    return tuple(int(np.clip(x*s,0,255)) for x in c)

def mix(a,b,t):
    t=np.clip(t,0,1)
    return tuple(int(x+(y-x)*t) for x,y in zip(a,b))

def smooth(x):
    x=np.clip(x,0,1)
    return x*x*(3-2*x)

class Camera:
    """Perspective projection, independent of physical simulation."""
    def __init__(self,pos,target=(0,0,0),f=970):
        self.pos=np.array(pos,float)
        self.forward=unit(np.asarray(target)-self.pos)
        self.right=unit(np.cross(self.forward,[0,1,0]))
        self.up=np.cross(self.right,self.forward)
        self.f=f
    def project(self,p):
        p=np.asarray(p,float)
        r=p-self.pos
        z=r@self.forward
        z=np.maximum(z,.35)
        return np.stack([W/2+self.f*(r@self.right)/z,H/2-self.f*(r@self.up)/z],axis=-1),z

def background():
    y,x=np.mgrid[-1:1:complex(H),-1:1:complex(W)]
    c=np.exp(-3.6*x*x-4.5*y*y)
    left=np.exp(-5*(x+.58)**2-7*y*y)
    right=np.exp(-5*(x-.58)**2-7*y*y)
    a=np.zeros((H,W,3),float)
    a[:]=BG
    a+=c[...,None]*np.array([5,3,10])
    a+=left[...,None]*np.array([9,2,16])
    a+=right[...,None]*np.array([13,4,2])
    return Image.fromarray(np.clip(a,0,255).astype(np.uint8))
BASE=background()

class Scene:
    def __init__(self,camera):
        self.cam=camera
        self.back=BASE.copy()
        self.em=Image.new('RGB',(W,H))
        self.draw=ImageDraw.Draw(self.em)
        self.b=ImageDraw.Draw(self.back)
    def line(self,p,c,w=1,brightness=1,emissive=True):
        xy,z=self.cam.project(p)
        if len(xy)<2: return
        points=list(map(tuple,np.clip(xy,-4000,4000)))
        col=rgb(c,brightness)
        (self.draw if emissive else self.b).line(points,fill=col,width=max(1,int(w)),joint='curve')
    def point(self,p,c,r,brightness=1,emissive=True):
        xy,z=self.cam.project(p)
        x,y=xy
        if x<-100 or x>W+100 or y<-100 or y>H+100: return
        r=max(.75,r*9/float(z))
        d=self.draw if emissive else self.b
        d.ellipse((x-r,y-r,x+r,y+r),fill=rgb(c,brightness))
    def face(self,p,col):
        xy,z=self.cam.project(p)
        self.b.polygon([tuple(v) for v in xy],fill=col)
    def output(self,fade=1):
        # Optical bloom, with no artificial detector overlay or noisy TV-style grain.
        wide=self.em.filter(ImageFilter.GaussianBlur(13))
        soft=self.em.filter(ImageFilter.GaussianBlur(3.5))
        out=ImageChops.add(self.back,wide.point(lambda a: int(a*.95)))
        out=ImageChops.add(out,soft.point(lambda a: int(a*.85)))
        out=ImageChops.add(out,self.em)
        return Image.blend(Image.new('RGB',(W,H),BG),out,float(np.clip(fade,0,1)))

def make_event(seed,pairs,energy):
    rng=np.random.default_rng(seed)
    # Balanced charged-pion multiplicities and two proton remnants conserve
    # the incoming +2e charge. Project random momenta to the COM frame,
    # then solve one common momentum scale for the required total energy.
    masses=np.array([M_PROTON,M_PROTON]+[M_PION]*(2*pairs))
    charge=np.array([1,1]+[1,-1]*pairs)
    rng.shuffle(charge[2:])
    axes=[]
    for sign in (-1,1):
        axes.append(unit([sign,rng.normal(0,.12),rng.normal(0,.12)])*rng.uniform(2.0,4.2))
    jet=unit([1.,rng.normal(0,.18),rng.normal(0,.25)])
    for i in range(2*pairs):
        sign=1 if rng.random()>.5 else -1
        # Two broad, jet-like streams plus soft wide-angle particles, intentionally
        # not a QCD probability distribution.
        direction=unit(sign*jet+rng.normal(0,.30,size=3)) if i%3 else unit(rng.normal(size=3))
        magnitude=float(np.clip(rng.lognormal(-.25,.88),.09,4.6))
        axes.append(direction*magnitude)
    momenta=np.asarray(axes)
    momenta-=momenta.mean(axis=0)
    lo,hi=0.,100.
    for _ in range(90):
        mid=(lo+hi)/2
        if np.sqrt(masses*masses+np.sum((mid*momenta)**2,axis=1)).sum()<energy:lo=mid
        else:hi=mid
    momenta*= (lo+hi)/2
    energies=np.sqrt(masses*masses+np.sum(momenta**2,axis=1))
    assert np.allclose(momenta.sum(axis=0),0,atol=1e-10)
    assert abs(energies.sum()-energy)<1e-9
    assert charge.sum()==2
    incoming=np.sqrt((energy/2)**2-M_PROTON**2)
    assert abs(2*np.sqrt(incoming**2+M_PROTON**2)-energy)<1e-9
    return momenta,energies,charge,incoming

def tracks_for(event,ct):
    """Exact relativistic helical orbits in uniform B along the beam (x) axis."""
    p,e,q,_=event
    v=p/e[:,None]
    omega=-K*B*q/e
    t=np.asarray(ct)[None,:]
    phase=omega[:,None]*t
    s,c=np.sin(phase),np.cos(phase)
    vx,vy,vz=v[:,0,None],v[:,1,None],v[:,2,None]
    om=omega[:,None]
    return np.stack([vx*t,(vy*s+vz*(c-1))/om,(vy*(1-c)+vz*s)/om],axis=-1)

ENERGIES=[48,65,56]
EVENTS=[make_event(731,24,ENERGIES[0]),make_event(991,32,ENERGIES[1]),make_event(311,27,ENERGIES[2])]
for event in EVENTS:
    path=tracks_for(event,np.array([0.,.001,2.1]))
    assert np.allclose(path[:,0,:],0)
    assert np.allclose(path[:,1,:]/.001,event[0]/event[1][:,None],atol=.01)
    # Lorentz force changes momentum direction, not speed.
    p,e,q,_=event
    vel=p/e[:,None]; phase=-K*B*q/e*2.1
    rotated=np.stack([vel[:,0],vel[:,1]*np.cos(phase)-vel[:,2]*np.sin(phase),vel[:,1]*np.sin(phase)+vel[:,2]*np.cos(phase)],axis=1)
    assert np.allclose(np.linalg.norm(vel,axis=1),np.linalg.norm(rotated,axis=1))
print('Collision conservation and Lorentz integrator checks passed',flush=True)

CYCLE=6.5
BEAM_RNG=np.random.default_rng(21)
OFFSETS=BEAM_RNG.normal(size=(64,3))*np.array([.55,.15,.15])
BEAM_BRIGHT=BEAM_RNG.uniform(.30,1,64)

def ring_x(x,r,n=150):
    a=np.linspace(0,2*np.pi,n)
    return np.stack([np.full(n,x),r*np.cos(a),r*np.sin(a)],axis=1)

def collision(t):
    idx=min(int(t//CYCLE),len(EVENTS)-1)
    u=t-idx*CYCLE; hit=1.85; ev=EVENTS[idx]
    # Perspective camera eases toward the interaction region, with a subtle orbit.
    cam=Camera([0.5+.65*math.sin(.6*u+idx),.65+.45*math.cos(.5*u+idx),10.3-.65*smooth(u/5.5)],f=940)
    scene=Scene(cam)
    # Uncluttered optical scene: the physical tracks, rather than a graphic grid,
    # make up the image. The cylindrical cutoff is used only for path retention.
    if u<hit:
        # Two ultra-relativistic, equal/opposite proton beams; transverse bunch
        # envelope is a stylistic depiction, not additional generated reaction products.
        v=ev[3]/(ENERGIES[idx]/2)
        distance=(hit-u)*7.2*v
        for sign,col in [(-1,PURPLE),(1,COPPER)]:
            for j,off in enumerate(OFFSETS):
                p=np.array([sign*distance,0.,0.])+off*(.75+.25*distance/13)
                p[0]+=sign*abs(off[0])*.7
                q=p+np.array([sign*(.8+1.8*BEAM_BRIGHT[j]),0,0])
                scene.line([q,p],col,1+int(BEAM_BRIGHT[j]>.8),BEAM_BRIGHT[j]*.56)
                scene.point(p,mix(col,CREAM,.3),1.9,BEAM_BRIGHT[j])
            p=np.array([sign*distance,0,0])
            scene.line([p+np.array([sign*3.5,0,0]),p],col,5,.8)
            scene.point(p,CREAM,5.5,1)
    else:
        dt=u-hit
        end_ct=min(13.5,dt*4.8)
        ts=np.linspace(0,end_ct,110)
        tracks=tracks_for(ev,ts)
        # Draw in depth order. Persistent tracks fade softly; brighter heads travel
        # at p/E, and low-momentum particles visibly curl more in the field.
        order=np.argsort(-np.mean(cam.project(tracks)[1],axis=1))
        fade=smooth((CYCLE-u)/1.35)
        for i in order:
            line=tracks[i]; q=ev[2][i]
            col=mix(PURPLE,CREAM,.13+.24*(i%4)/3) if q<0 else mix(COPPER,AMBER,.15+.65*(i%5)/4)
            if i<2: col=CREAM
            # The retained track ends at the approximate cylindrical detector boundary.
            inside=(np.abs(line[:,0])<8.8)&(np.linalg.norm(line[:,1:],axis=1)<5.2)
            check=np.flatnonzero(~inside)
            end=int(check[0])+1 if len(check) else len(line)
            line=line[:end]
            if len(line)<2:continue
            frac=np.linalg.norm(ev[0][i])/max(np.linalg.norm(ev[0],axis=1))
            # Thin bright core and warm depth-varying trail.
            scene.line(line,col,2 if frac>.32 else 1,.72*fade)
            tail=line[max(0,len(line)-16):]
            scene.line(tail,mix(col,CREAM,.46),2,.98*fade)
            if end==len(ts): scene.point(line[-1],mix(col,CREAM,.75),1.45+frac*1.7,fade)
            if i%3==0:
                for k in range(18,len(line),20):scene.point(line[k],col,1.1,.65*fade)
        # Single smooth optical pulse at the vertex, not a second physical explosion.
        flash=math.exp(-dt*9)
        if flash>.006:scene.point([0,0,0],CREAM,2+19*flash,flash)
        scene.point([0,0,0],AMBER,3.1,.82*fade)
    return scene.output(min(smooth(u/.4),smooth((CYCLE-u)/.55)))

# A point magnetic dipole with moment +x, and a coil wound round the x axis.
# Flux from vector potential integrated round each turn; exact for this idealization.
N=24; RADIUS=.86; X_TURNS=np.linspace(-1.65,1.65,N); MOMENT=4.6
RESISTANCE=2.2; INDUCTANCE=.12; PERIOD=12.
def position(t):return -3.85*np.cos(2*np.pi*t/PERIOD)
def velocity(t):return 3.85*2*np.pi/PERIOD*np.sin(2*np.pi*t/PERIOD)
def linked_flux(x):
    d=X_TURNS-x
    return np.sum(MU0*MOMENT*RADIUS**2/(2*(RADIUS**2+d*d)**1.5))
def emf(t):
    d=X_TURNS-position(t)
    dphidx=np.sum(3*MU0*MOMENT*RADIUS**2*d/(2*(RADIUS**2+d*d)**2.5))
    return -dphidx*velocity(t)
for t in (1.1,2.4,4.2,6.7,9.2):
    assert np.isclose(emf(t),-(linked_flux(position(t+1e-4))-linked_flux(position(t-1e-4)))/2e-4,rtol=1e-5,atol=1e-12)
# Integrate the RL response to periodic steady state with an exponential midpoint step.
steps=int(PERIOD*600); dt=PERIOD/steps
I=0.; coef=math.exp(-RESISTANCE*dt/INDUCTANCE)
current=np.zeros(steps+1)
for k in range(steps*3):
    I=I*coef+(1-coef)*emf(((k+.5)%steps)*dt)/RESISTANCE
    if k>=steps*2:current[k-steps*2+1]=I
current[0]=current[-1]
assert max(abs(current))>0
print('Faraday-law finite-difference and RL response checks passed',flush=True)
IMAX=max(abs(current))
phase_current=np.cumsum(current)*dt*3.0/IMAX

def cuboid(x0,x1,half=.31):
    return np.array([[x0,-half,-half],[x0,-half,half],[x0,half,half],[x0,half,-half],
                     [x1,-half,-half],[x1,-half,half],[x1,half,half],[x1,half,-half]])
FACES=[[0,1,2,3],[4,7,6,5],[0,4,5,1],[3,2,6,7],[0,3,7,4],[1,5,6,2]]
def induction(t):
    x=position(t); i=float(np.interp(t,np.linspace(0,PERIOD,steps+1),current)); a=abs(i)/IMAX
    cam=Camera([2.8+0.2*np.cos(2*np.pi*t/PERIOD),2.3,8.8],f=1010)
    scene=Scene(cam)
    # Axis-aligned thin circular turns and genuine perspective depth. Calculate
    # the ideal point dipole's exact field-line surfaces r=C sin^2(theta).
    theta=np.linspace(.10,np.pi-.10,220)
    for c in (1.2,1.75,2.55,3.4):
        rr=c*np.sin(theta)**2
        for az in np.linspace(0,2*np.pi,8,endpoint=False):
            p=np.stack([x+rr*np.cos(theta),rr*np.sin(theta)*np.cos(az),rr*np.sin(theta)*np.sin(az)],axis=1)
            # Omit any path inside the finite visual magnet (dipole singularity is not rendered).
            mask=(np.abs(p[:,0]-x)>.57)|(np.abs(p[:,1])>.32)|(np.abs(p[:,2])>.32)
            hits=np.flatnonzero(mask)
            if len(hits)>1:
                p=p[hits[0]:hits[-1]+1]
                scene.line(p,PURPLE,1,.20+.13*(c/3.4))
                k=(int((t*22+az*10)%len(p)))
                scene.point(p[k],PURPLE,1.15,.5)
    # Copper helix, rendered in back/front segments for magnet occlusion.
    phi=np.linspace(0,2*np.pi*N,2200)
    xx=np.linspace(-1.65,1.65,len(phi))
    coil=np.stack([xx,RADIUS*np.cos(phi),RADIUS*np.sin(phi)],axis=1)
    wire=mix((122,65,43),AMBER,.23+.42*a)
    depth=(coil-cam.pos)@cam.forward
    axis_depth=(-cam.pos)@cam.forward
    def segments(front):
        mask=depth<axis_depth-(xx*cam.forward[0])*-1
        if not front:mask=~mask
        runs=np.split(np.arange(len(coil)),np.flatnonzero(np.diff(mask))+1)
        for ids in runs:
            if len(ids)>1 and mask[ids[0]]:
                p=coil[ids]
                scene.line(p,rgb(wire,.38),7,1,False)
                scene.line(p,wire,3,.65,False)
                scene.line(p,AMBER,1,.16+.23*a)
    segments(False)
    # Draw shaded magnet faces far to near; mesh is a visual bar-magnet marker.
    faces=[]
    for lo,hi,col in [(x-.58,x,PURPLE),(x,x+.58,COPPER)]:
        vertices=cuboid(lo,hi)
        for fidx,face in enumerate(FACES):
            pts=vertices[face]
            d=cam.project(pts)[1].mean()
            faces.append((d,pts,rgb(col,[.52,.7,.36,.94,.61,.83][fidx])))
    for _,pts,col in sorted(faces,key=lambda f:-f[0]):
        scene.face(pts,col)
        scene.line(np.vstack([pts,pts[0]]),CREAM,1,.10,False)
    # Glow from outward field lines is intentionally translucent over the model.
    try: font=ImageFont.truetype('DejaVuSans.ttf',15)
    except OSError: font=ImageFont.load_default()
    for xx,label in ((x-.29,'S'),(x+.29,'N')):
        xy,_=cam.project([xx,0,.321])
        scene.b.text(tuple(xy),label,fill=CREAM,font=font,anchor='mm')
    segments(True)
    # Direction of the induced current is shown by flow markers around the
    # winding, evaluated from the computed signed RL current.
    if a>.025:
        for j in range(9):
            q=(j/.9+np.interp(t,np.linspace(0,PERIOD,steps+1),phase_current))% (2*np.pi)
            xj=-1.63+j*(3.26/8)
            pts=[[xj,RADIUS*math.cos(q-.24*np.sign(i)),RADIUS*math.sin(q-.24*np.sign(i))],[xj,RADIUS*math.cos(q),RADIUS*math.sin(q)]]
            scene.line(pts,AMBER,2,.5+.5*a)
            scene.point(pts[-1],CREAM,2.3,.4+.6*a)
    return scene.output(min(smooth(t/.55),smooth((PERIOD-t)/.55)))

def render(name,fn,duration,poster_time):
    dst=ROOT/(name+'.mp4')
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{W}x{H}','-framerate',str(FPS),'-i','-','-an','-c:v','libx264','-preset','fast','-crf','30','-pix_fmt','yuv420p','-movflags','+faststart',str(dst)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as p:
        for n in range(round(FPS*duration)):
            p.stdin.write(fn(n/FPS).tobytes())
        p.stdin.close()
        if p.wait()!=0:raise RuntimeError(name)
    fn(poster_time).save(ROOT/(name+'.webp'),quality=84)
    print(name,dst.stat().st_size,flush=True)

if __name__=='__main__':
    render('particle-collision',collision,CYCLE*len(EVENTS),3.35)
    render('electromagnetic-induction',induction,PERIOD,3.05)
