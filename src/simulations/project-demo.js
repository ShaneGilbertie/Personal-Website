// Responsive, visibility-aware adaptation of the curated offline demo.
import * as P from './project-physics.js';
const PALETTE=['#ffd08e','#c3a1ea','#e28c60','#f7ebdc','#9c86c5','#e5bc88','#b2a3f5','#f0d7b0'];
export function mountProjectDemo(root){
  const orbit=root.dataset.projectDemo==='nbody';
  const canvas=root.querySelector('canvas'),ctx=canvas.getContext('2d');
  const count=root.querySelector('[data-count]'),speed=root.querySelector('[data-speed]');
  const toggle=root.querySelector('[data-play]'),resetButton=root.querySelector('[data-reset]');
  const startingAngle=root.querySelector('[data-start-angle]'),trailToggle=root.querySelector('[data-trails]');
  const metric=root.querySelector('[data-metric]');
  if(!ctx){metric.textContent='Canvas unavailable. Download the Python source below.';return;}
  const reduced=matchMedia('(prefers-reduced-motion: reduce)');
  let playing=!reduced.matches,visible=false,raf=0,last=0,acc=0,time=0,energy0=0,bodies=[],trails=[],y=[],m=[],l=[],w=1000,h=500;
  function energy(){return orbit?P.nbodyEnergy(bodies):P.pendulumEnergy(y,m,l);}
  function play(next){playing=next;toggle.textContent=next?'Pause':'Play';toggle.setAttribute('aria-pressed',String(next));last=0;acc=0;sync();}
  function reset(){
    const n=Number(count.value);
    if(orbit){
      const mass=1800;bodies=[{m:mass,r:[0,0,0],v:[0,0,0]}];
      for(let i=1;i<n;i++){
        const a=i*2.39996323,r=14+i*4.5,s=Math.sqrt(mass*r*r/Math.pow(r*r+1,1.5));
        bodies.push({m:1+i*.15,r:[r*Math.cos(a),r*Math.sin(a),0],v:[-s*Math.sin(a),s*Math.cos(a),0]});
      }
      for(let k=0;k<3;k++)bodies[0].v[k]=-bodies.slice(1).reduce((sum,b)=>sum+b.m*b.v[k],0)/mass;
      trails=bodies.map(()=>[]);
    }else{
      m=Array(n).fill(1);l=Array.from({length:n},(_,i)=>.85+.12*Math.cos(i*1.7));
      const angle=Number(startingAngle.value)*Math.PI/180;
      y=Array.from({length:n},(_,i)=>angle-.55*Math.sin(i*1.2)).concat(Array(n).fill(0));
    }
    energy0=energy();time=0;acc=0;last=0;draw();
  }
  function dot(x,y,r,color){
    ctx.fillStyle=color;ctx.beginPath();ctx.arc(x,y,r,0,2*Math.PI);ctx.fill();
  }
  function draw(){
    ctx.fillStyle='#0b0911';ctx.fillRect(0,0,w,h);
    ctx.lineWidth=1;ctx.strokeStyle='#ffffff0b';
    for(let i=0;i<w;i+=40){ctx.beginPath();ctx.moveTo(i,0);ctx.lineTo(i,h);ctx.stroke();}
    for(let i=0;i<h;i+=40){ctx.beginPath();ctx.moveTo(0,i);ctx.lineTo(w,i);ctx.stroke();}
    if(orbit){
      const scale=Math.min(w,h)/(2*(14+(bodies.length-1)*4.5+10)),cx=w/2,cy=h/2;
      const map=r=>[cx+scale*r[0],cy-scale*r[1]];
      bodies.forEach((b,i)=>{
        const color=PALETTE[i%PALETTE.length],p=map(b.r);
        if(trailToggle.checked){
          ctx.strokeStyle=color;ctx.globalAlpha=.56;ctx.lineWidth=1.5;ctx.beginPath();
          trails[i].forEach((r,j)=>{const [x,y]=map(r);if(j)ctx.lineTo(x,y);else ctx.moveTo(x,y);});ctx.stroke();ctx.globalAlpha=1;
        }
        ctx.shadowColor=color;ctx.shadowBlur=i===0?14:5;dot(...p,i===0?9:4.5,color);ctx.shadowBlur=0;
      });
    }else{
      const pos=P.pendulumPositions(y.slice(0,m.length),l),scale=Math.min(w*.43,h*.42)/(l.reduce((s,v)=>s+v,0)+.1),cx=w/2,cy=h/2;
      ctx.strokeStyle='#c9bbd3';ctx.lineWidth=3;ctx.beginPath();ctx.moveTo(cx,cy);
      pos.slice(1).forEach(p=>ctx.lineTo(cx+scale*p[0],cy+scale*p[1]));ctx.stroke();
      pos.forEach((p,i)=>dot(cx+scale*p[0],cy+scale*p[1],i===0?5:7,i===0?'#b8aabf':PALETTE[(i-1)%PALETTE.length]));
    }
    const drift=(energy()-energy0)/Math.max(Math.abs(energy0),1e-10);
    metric.textContent='Time '+time.toFixed(2)+(orbit?'':' s')+' · Relative energy change '+drift.toExponential(2);
  }
  function frame(now){
    raf=0;if(!visible||!playing||document.hidden)return;
    const dt=last?Math.min((now-last)/1000,.05):0;last=now;acc+=dt*Number(speed.value)*(orbit?2:1);
    const step=orbit?.01:.005;let steps=0;
    while(acc>=step&&steps<25){
      if(orbit)P.verlet(bodies,step);else y=P.rk4(y,step,z=>P.pendulumRhs(z,m,l));
      time+=step;acc-=step;steps++;
    }
    if(orbit&&steps){bodies.forEach((b,i)=>{trails[i].push([...b.r]);if(trails[i].length>300)trails[i].shift();});}
    if(!Number.isFinite(energy())){play(false);metric.textContent='Numerical instability detected; reset to continue.';return;}
    draw();sync();
  }
  function sync(){
    if(playing&&visible&&!document.hidden){if(!raf)raf=requestAnimationFrame(frame);}
    else{if(raf)cancelAnimationFrame(raf);raf=0;last=0;}
  }
  const observer=new IntersectionObserver(entries=>{visible=entries[0].isIntersecting;draw();sync();},{threshold:.03});
  observer.observe(canvas);
  const resize=new ResizeObserver(()=>{
    const width=canvas.clientWidth,height=canvas.clientHeight;if(!width||!height)return;
    const ratio=Math.min(devicePixelRatio||1,2);w=width;h=height;canvas.width=Math.round(w*ratio);canvas.height=Math.round(h*ratio);ctx.setTransform(ratio,0,0,ratio,0,0);draw();
  });
  resize.observe(canvas);
  toggle.addEventListener('click',()=>play(!playing));resetButton.addEventListener('click',reset);
  count.addEventListener('change',reset);trailToggle?.addEventListener('change',draw);
  startingAngle?.addEventListener('input',()=>{root.querySelector('[data-angle-output]').textContent=startingAngle.value+'°';reset();});
  const visibility=()=>sync();
  const motion=()=>{if(reduced.matches)play(false);};
  document.addEventListener('visibilitychange',visibility);reduced.addEventListener('change',motion);
  window.addEventListener('pagehide',()=>{if(raf)cancelAnimationFrame(raf);raf=0;last=0;});
  window.addEventListener('pageshow',sync);
  reset();play(playing);
  return ()=>{if(raf)cancelAnimationFrame(raf);observer.disconnect();resize.disconnect();document.removeEventListener('visibilitychange',visibility);reduced.removeEventListener('change',motion);};
}
