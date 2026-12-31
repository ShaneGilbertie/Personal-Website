"""Render the two silent, illustrative scientific clips (Python + Pillow + ffmpeg)."""
from pathlib import Path
import math
import random
import subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 960, 480, 24
ROOT = Path(__file__).resolve().parents[1] / "public" / "animations"
ROOT.mkdir(parents=True, exist_ok=True)
BG = (15, 13, 20)
VIOLET, COPPER, GOLD, CREAM = (174, 126, 223), (213, 118, 95), (238, 169, 87), (248, 232, 210)
CX, CY = W / 2, H / 2

def mix(a, b, t):
    return tuple(int(x + (y-x)*max(0,min(1,t))) for x,y in zip(a,b))

def glowline(im, pts, color, width=2, intensity=1):
    if len(pts) < 2: return
    d = ImageDraw.Draw(im)
    d.line(pts, fill=mix(BG,color,.14*intensity), width=width+6, joint="curve")
    d.line(pts, fill=mix(BG,color,.30*intensity), width=width+3, joint="curve")
    d.line(pts, fill=mix(BG,color,intensity), width=width, joint="curve")

def dot(im,x,y,color,r=4,strength=1):
    d=ImageDraw.Draw(im)
    for rad,a in [(r*4,.07),(r*2.5,.15),(r*1.5,.35),(r,1)]:
        d.ellipse((x-rad,y-rad,x+rad,y+rad),fill=mix(BG,color,a*strength))

def fade(im, a):
    return Image.blend(Image.new("RGB",(W,H),BG),im,max(0,min(1,a)))

def font(size):
    try: return ImageFont.truetype("DejaVuSans.ttf",size)
    except OSError: return ImageFont.load_default()

def detector_background():
    im=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(im)
    for r in (48,90,136,182,227,278,327,380):
        d.ellipse((CX-r,CY-r,CX+r,CY+r),outline=(38,31,48),width=1)
    for i in range(24):
        a=math.tau*i/24
        d.line([(CX+48*math.cos(a),CY+48*math.sin(a)),(CX+380*math.cos(a),CY+380*math.sin(a))],fill=(28,25,35),width=1)
    d.line((0,CY,W,CY),fill=(49,40,51),width=1)
    return im
DETECTOR=detector_background()
rng=random.Random(1776)
tracks=[]
for i in range(26):
    angle=math.tau*(i+rng.uniform(-.32,.32))/26
    radius=rng.uniform(130,360)
    curvature=rng.choice((-1,1))*rng.uniform(.40,2.9)
    tracks.append((angle,radius,curvature,rng.choice([VIOLET,COPPER,GOLD,CREAM]),rng.uniform(.0,.35)))

def collision(t):
    im=DETECTOR.copy()
    hit=2.25
    if t<hit:
        q=t/hit
        for side,color in [(-1,VIOLET),(1,GOLD)]:
            x=CX+side*(CX+70)*(1-q)
            trail=side*min(250,185+65*q)
            glowline(im,[(x+trail,CY),(x,CY)],color,2,.65)
            dot(im,x,CY,color,5)
    else:
        dt=t-hit
        for ang,r,k,c,delay in tracks:
            u=max(0,min(1,(dt-delay)/2.2))
            if u<=0: continue
            power=max(0,min(1,(6.9-t)/1.15))
            pts=[]
            for j in range(max(2, int(90*u))+1):
                s=u*j/max(2,int(90*u))
                # Arc of constant signed curvature, a stylized charged-particle track.
                x=CX+r*(math.sin(ang+k*s)-math.sin(ang))/k
                y=CY-r*(math.cos(ang+k*s)-math.cos(ang))/k
                pts.append((x,y))
            glowline(im,pts,c,2,power*.85)
            if u<1: dot(im,*pts[-1],c,2.5,power)
        if dt<.65:
            a=max(0,1-dt/.65)
            dot(im,CX,CY,CREAM,12+15*dt,a)
            d=ImageDraw.Draw(im)
            r=9+dt*165
            d.ellipse((CX-r,CY-r,CX+r,CY+r),outline=mix(BG,GOLD,a*.68),width=2)
    return fade(im,min(t/.60,(8-t)/.85,1))

def solenoid_background():
    im=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(im)
    for x in range(0,W,48): d.line((x,0,x,H),fill=(24,21,30))
    for y in range(0,H,48): d.line((0,y,W,y),fill=(24,21,30))
    d.line((0,CY,W,CY),fill=(55,44,58),width=1)
    return im
SOL=solenoid_background()
COILS=[340+33*i for i in range(10)]
def coil_points(x,a,b):
    return [(x+25*math.cos(a+(b-a)*i/64), CY+111*math.sin(a+(b-a)*i/64)) for i in range(65)]
def flux(x):
    # Proxy for linked flux using the on-axis dipole field of a finite-radius loop.
    return sum((1+((c-x)/110)**2)**-1.5 for c in COILS)

def induction(t):
    im=SOL.copy()
    phase=math.tau*t/12
    xm=CX-650*math.cos(phase)
    v=650*math.tau/12*math.sin(phase)
    emf=-(flux(xm+1)-flux(xm-1))/2*v
    strength=min(1,abs(emf)/11)
    wire=mix((113,70,53),GOLD,.18+.75*strength)
    # Back half of each coil.
    for x in COILS:
        glowline(im,coil_points(x,math.pi/2,3*math.pi/2),wire,3,.52)
    # Cross-section of dipole-field integral curves, translated with the magnet.
    for R in (90,135,190,258,340,450):
        for sign in (-1,1):
            pts=[]
            for k in range(151):
                th=.12+(math.pi-.24)*k/150
                r=R*math.sin(th)**2
                pts.append((xm+r*math.cos(th),CY+sign*r*math.sin(th)))
            glowline(im,pts,VIOLET,1,.64)
            # Tangent arrow points away from north (right) toward south (left).
            at=75
            x,y=pts[at]; dx=pts[at+2][0]-x; dy=pts[at+2][1]-y
            a=math.atan2(dy,dx)
            for da in (-.5,.5):
                glowline(im,[(x-7*math.cos(a+da),y-7*math.sin(a+da)),(x,y)],VIOLET,1,.85)
    d=ImageDraw.Draw(im)
    # The magnet moves through the open solenoid along its axis.
    d.rounded_rectangle((xm-70,CY-26,xm+70,CY+26),radius=4,fill=(32,25,39),outline=CREAM,width=2)
    d.rectangle((xm-68,CY-24,xm,CY+24),fill=(91,57,128))
    d.rectangle((xm,CY-24,xm+68,CY+24),fill=(147,76,52))
    d.text((xm-35,CY),"S",fill=CREAM,font=font(21),anchor="mm")
    d.text((xm+35,CY),"N",fill=CREAM,font=font(21),anchor="mm")
    # Front half of each coil frames the magnet.
    for x in COILS:
        glowline(im,coil_points(x,-math.pi/2,math.pi/2),wire,3,.89)
    # Reversing current cue: visible when the linked flux is changing.
    if strength>.08:
        center=COILS[-1]+66
        pts=coil_points(center,-1.15,1.15)
        if emf<0: pts.reverse()
        glowline(im,pts,GOLD,2,strength)
        x,y=pts[-1]; dx=x-pts[-3][0]; dy=y-pts[-3][1]
        a=math.atan2(dy,dx)
        d=ImageDraw.Draw(im)
        d.polygon([(x,y),(x-12*math.cos(a-.45),y-12*math.sin(a-.45)),(x-12*math.cos(a+.45),y-12*math.sin(a+.45))],fill=mix(BG,GOLD,strength))
    return fade(im,min(t/.50,(12-t)/.50,1))

def render(name,fn,duration,poster_time):
    dst=ROOT/(name+".mp4")
    cmd=["ffmpeg","-hide_banner","-loglevel","error","-y","-f","rawvideo","-pixel_format","rgb24","-video_size",f"{W}x{H}","-framerate",str(FPS),"-i","-","-an","-c:v","libx264","-preset","fast","-crf","28","-pix_fmt","yuv420p","-movflags","+faststart",str(dst)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as p:
        for n in range(round(FPS*duration)):
            p.stdin.write(fn(n/FPS).tobytes())
        p.stdin.close()
        if p.wait()!=0: raise RuntimeError(name)
    fn(poster_time).save(ROOT/(name+".webp"),quality=84)
    print(name,dst.stat().st_size,flush=True)

if __name__=="__main__":
    render("particle-collision",collision,8,4.2)
    render("electromagnetic-induction",induction,12,3.2)
