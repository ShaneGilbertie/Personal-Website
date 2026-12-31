// Decorative projection of synthetic charged-particle trajectories.
import {collisionEvent,randomGenerator,trackPosition} from './physics.js';

const CYCLE=6.4, HIT=1.45, CT=14, SAMPLES=105;
const COLORS=['#ae77da','#d78053','#f5b56b','#ffe5c9','#c1a3ed'];

export function makeBannerEvent(seed) {
  const rng=randomGenerator(seed);
  const event=collisionEvent({seed,pionPairs:22+Math.floor(rng()*13),energy:56});
  const angle=rng()*Math.PI*2;
  const c=Math.cos(angle),s=Math.sin(angle);
  const tracks=event.particles.map((particle,index)=>{
    const points=[];
    for(let k=0;k<SAMPLES;k++){
      const [x,y,z]=trackPosition(particle,CT*k/(SAMPLES-1),3.8);
      const rotatedY=y*c-z*s,depth=y*s+z*c;
      // Artistic projection into the wide, shallow decorative strip.
      const perspective=1/(1+.036*depth);
      points.push([x*perspective,rotatedY*perspective]);
    }
    return {points,color:index<2?COLORS[3]:particle.charge<0?COLORS[index%2===0?0:4]:COLORS[index%3===0?3:index%2===0?1:2]};
  });
  return tracks;
}

export function mountCollisionBanner(root) {
  const canvas=root.querySelector('[data-banner-canvas]');
  const poster=root.querySelector('[data-banner-poster]');
  const toggle=root.querySelector('[data-banner-toggle]');
  const ctx=canvas?.getContext('2d');
  if(!ctx)return;
  const motion=matchMedia('(prefers-reduced-motion: reduce)');
  let seed=crypto.getRandomValues(new Uint32Array(1))[0],tracks=makeBannerEvent(seed);
  let playing=!motion.matches,visible=false,raf=0,last=0,t=0,w=0,h=0;
  function sync(){
    if(playing&&visible&&!document.hidden&&w&&h){
      if(!raf)raf=requestAnimationFrame(frame);
    }else{
      if(raf)cancelAnimationFrame(raf);
      raf=0;last=0;
    }
  }
  function updateToggle(){
    toggle.textContent=playing?'Pause animation':'Play animation';
    toggle.setAttribute('aria-label',(playing?'Pause':'Play')+' decorative particle animation');
  }
  function resize(){
    w=root.clientWidth;h=root.clientHeight;if(!w||!h)return;
    const ratio=Math.min(devicePixelRatio||1,1.5);
    canvas.width=Math.round(w*ratio);canvas.height=Math.round(h*ratio);
    ctx.setTransform(ratio,0,0,ratio,0,0);
    if(!motion.matches){draw();canvas.hidden=false;poster.hidden=true;}
    sync();
  }
  function draw(){
    const cx=w/2,cy=h/2,sx=w/20,sy=h/6.8;
    const background=ctx.createRadialGradient(cx,cy,0,cx,cy,Math.max(w*.55,h));
    background.addColorStop(0,'#1a1323');background.addColorStop(.55,'#100d16');background.addColorStop(1,'#0b0911');
    ctx.globalCompositeOperation='source-over';ctx.globalAlpha=1;ctx.shadowBlur=0;
    ctx.fillStyle=background;ctx.fillRect(0,0,w,h);
    ctx.globalCompositeOperation='lighter';
    if(t<HIT){
      const progress=t/HIT;
      for(const side of [-1,1]){
        const x=cx+side*(w*.64)*(1-progress),color=side<0?COLORS[0]:COLORS[2];
        const trailing=x+side*w*.23;
        const g=ctx.createLinearGradient(x,cy,trailing,cy);
        g.addColorStop(0,color);g.addColorStop(1,'transparent');
        ctx.strokeStyle=g;ctx.lineWidth=1.7;ctx.shadowColor=color;ctx.shadowBlur=7;
        ctx.beginPath();ctx.moveTo(x,cy);ctx.lineTo(trailing,cy);ctx.stroke();
        ctx.fillStyle=COLORS[3];ctx.beginPath();ctx.arc(x,cy,2.7,0,Math.PI*2);ctx.fill();
      }
    }else{
      const elapsed=t-HIT,fade=Math.min(1,Math.max(0,(CYCLE-t)/1.25));
      const n=Math.max(2,Math.min(SAMPLES,Math.floor(elapsed*41)));
      // Draw translucent glow followed by a narrow bright track and leading point.
      for(const tr of tracks){
        ctx.beginPath();
        for(let i=0;i<n;i++){
          const [x,y]=tr.points[i];
          if(i===0)ctx.moveTo(cx+x*sx,cy+y*sy);else ctx.lineTo(cx+x*sx,cy+y*sy);
        }
        ctx.strokeStyle=tr.color;ctx.shadowColor=tr.color;ctx.shadowBlur=4;
        ctx.lineWidth=1.2;ctx.globalAlpha=.43*fade;ctx.stroke();
        ctx.shadowBlur=0;ctx.lineWidth=.65;ctx.globalAlpha=.60*fade;ctx.stroke();
        const [x,y]=tr.points[n-1];
        ctx.fillStyle=tr.color;ctx.globalAlpha=.84*fade;
        ctx.beginPath();ctx.arc(cx+x*sx,cy+y*sy,1.25,0,Math.PI*2);ctx.fill();
      }
      const pulse=Math.exp(-elapsed*6);
      const glow=ctx.createRadialGradient(cx,cy,0,cx,cy,12+30*pulse);
      glow.addColorStop(0,'rgba(255,229,201,0.95)');
      glow.addColorStop(.18,'rgba(245,181,107,0.55)');
      glow.addColorStop(1,'rgba(174,119,218,0)');
      ctx.fillStyle=glow;ctx.globalAlpha=(.24+.76*pulse)*fade;
      ctx.beginPath();ctx.arc(cx,cy,12+30*pulse,0,Math.PI*2);ctx.fill();
    }
    ctx.globalAlpha=1;ctx.shadowBlur=0;ctx.globalCompositeOperation='source-over';
  }
  function frame(now){
    raf=0;if(!playing||!visible||document.hidden)return;
    const dt=last?Math.min((now-last)/1000,.1):0;last=now;t+=dt;
    if(t>=CYCLE){t%=CYCLE;seed=(seed+0x9e3779b9)>>>0;tracks=makeBannerEvent(seed);}
    draw();sync();
  }
  function applyMotion(){
    playing=!motion.matches;t=0;last=0;
    canvas.hidden=motion.matches;poster.hidden=!motion.matches;
    toggle.hidden=motion.matches;updateToggle();
    if(playing&&w&&h)draw();
    sync();
  }
  const observer=new IntersectionObserver(entries=>{visible=entries[0].isIntersecting;sync();},{threshold:.05});
  observer.observe(root);
  const resizeObserver=new ResizeObserver(resize);resizeObserver.observe(root);
  toggle.addEventListener('click',()=>{playing=!playing;updateToggle();sync();});
  motion.addEventListener('change',applyMotion);
  document.addEventListener('visibilitychange',sync);
  window.addEventListener('pagehide',()=>{if(raf)cancelAnimationFrame(raf);raf=0;last=0;});
  window.addEventListener('pageshow',sync);
  resize();applyMotion();
}
