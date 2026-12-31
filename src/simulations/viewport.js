import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';

export const COLORS={background:0x0b0911,purple:0xae77da,copper:0xd78053,amber:0xf5b56b,cream:0xffe5c9};
export function dotTexture(){
  const canvas=document.createElement('canvas');canvas.width=canvas.height=64;
  const ctx=canvas.getContext('2d');const g=ctx.createRadialGradient(32,32,0,32,32,31);
  g.addColorStop(0,'rgba(255,255,255,1)');g.addColorStop(.12,'rgba(255,255,255,.95)');g.addColorStop(.35,'rgba(255,255,255,.35)');g.addColorStop(1,'rgba(255,255,255,0)');
  ctx.fillStyle=g;ctx.fillRect(0,0,64,64);
  return new THREE.CanvasTexture(canvas);
}
export function disposeGroup(group){
  group.traverse(object=>{object.geometry?.dispose();if(object.material){const m=Array.isArray(object.material)?object.material:[object.material];m.forEach(x=>x.dispose())}});
  group.clear();
}
export function createViewport(root,{bloom=false,onFrame,onOrbitReset}={}){
  const stage=root.querySelector('.simulation-stage');
  const video=stage.querySelector('video');
  const controls=root.querySelector('.simulation-controls');
  const renderer=new THREE.WebGLRenderer({antialias:true,alpha:false,powerPreference:'high-performance'});
  renderer.setPixelRatio(Math.min(window.devicePixelRatio||1,1.5));
  renderer.setClearColor(COLORS.background,1);
  renderer.outputColorSpace=THREE.SRGBColorSpace;
  const canvas=renderer.domElement;canvas.className='simulation-canvas';canvas.tabIndex=0;
  canvas.setAttribute('aria-label','Interactive 3D scientific scene. Drag to orbit, or use the view angle control.');
  const scene=new THREE.Scene();scene.background=new THREE.Color(COLORS.background);
  const camera=new THREE.PerspectiveCamera(36,2,.1,100);
  let composer=null;
  if(bloom){
    composer=new EffectComposer(renderer);
    composer.addPass(new RenderPass(scene,camera));
    composer.addPass(new UnrealBloomPass(new THREE.Vector2(800,400),.9,.50,.36));
    composer.addPass(new OutputPass());
  }
  const angle=root.querySelector('[data-view-angle]');
  let orbit=12,yaw=0,zoom=1,playing=!matchMedia('(prefers-reduced-motion: reduce)').matches,visible=false,dirty=true,last=0,raf=0;
  const play=root.querySelector('[data-play]');
  function setPlaying(next){playing=next;play.textContent=playing?'Pause':'Play';play.setAttribute('aria-pressed',String(playing));last=0;dirty=true;}
  function setOrbit(value){orbit=(((value+180)%360+360)%360)-180;angle.value=String(Math.round(orbit));root.querySelector('[data-angle-value]').textContent=Math.round(orbit)+'°';dirty=true;}
  function positionCamera(){
    const a=orbit*Math.PI/180, y=yaw*Math.PI/180, radius=(bloom?10.5:8.55)/zoom*Math.max(1,1.65/camera.aspect);
    camera.position.set(Math.sin(y)*radius,Math.cos(y)*radius*Math.sin(a),Math.cos(y)*radius*Math.cos(a));
    camera.up.set(0,Math.cos(a),-Math.sin(a));camera.lookAt(0,0,0);
  }
  function resize(){const w=stage.clientWidth,h=stage.clientHeight;if(w<1||h<1)return;renderer.setSize(w,h,false);composer?.setSize(w,h);camera.aspect=w/h;camera.updateProjectionMatrix();dirty=true;}
  let drag=null;
  canvas.addEventListener('pointerdown',e=>{if(e.button!==0)return;drag={x:e.clientX,y:e.clientY};canvas.setPointerCapture(e.pointerId);canvas.classList.add('dragging')});
  canvas.addEventListener('pointermove',e=>{if(!drag)return;setOrbit(orbit+(e.clientY-drag.y)*.7);yaw=Math.max(-65,Math.min(65,yaw-(e.clientX-drag.x)*.35));drag={x:e.clientX,y:e.clientY};dirty=true;});
  function endDrag(){drag=null;canvas.classList.remove('dragging')}
  canvas.addEventListener('pointerup',endDrag);canvas.addEventListener('pointercancel',endDrag);canvas.addEventListener('lostpointercapture',endDrag);
  canvas.addEventListener('keydown',e=>{if(e.key==='ArrowUp'||e.key==='ArrowDown'){e.preventDefault();setOrbit(orbit+(e.key==='ArrowUp'?8:-8))}else if(e.key==='ArrowLeft'||e.key==='ArrowRight'){e.preventDefault();yaw=Math.max(-65,Math.min(65,yaw+(e.key==='ArrowLeft'?8:-8)));dirty=true;}});
  angle.addEventListener('input',()=>setOrbit(Number(angle.value)));
  play.addEventListener('click',()=>setPlaying(!playing));
  root.querySelector('[data-reset-view]').addEventListener('click',()=>{yaw=0;zoom=1;setOrbit(12);const z=root.querySelector('[data-zoom]');if(z)z.value='1';onOrbitReset?.()});
  const zoomControl=root.querySelector('[data-zoom]');if(zoomControl)zoomControl.addEventListener('input',()=>{zoom=Number(zoomControl.value);dirty=true});
  const reduced=matchMedia('(prefers-reduced-motion: reduce)');
  reduced.addEventListener('change',()=>{if(reduced.matches)setPlaying(false)});
  function frame(now){
    raf=requestAnimationFrame(frame);
    if(!visible||document.hidden){last=0;return;}
    const dt=last? Math.min((now-last)/1000,.08):0;last=now;
    if(playing||dirty){positionCamera();onFrame(playing?dt:0);if(composer)composer.render();else renderer.render(scene,camera);dirty=false;}
  }
  const observer=new IntersectionObserver(e=>{visible=e[0].isIntersecting;last=0;dirty=true}, {threshold:.02});observer.observe(stage);
  new ResizeObserver(resize).observe(stage);
  renderer.domElement.addEventListener('webglcontextlost',e=>{e.preventDefault();cancelAnimationFrame(raf);video.hidden=false;canvas.hidden=true;controls.hidden=true;root.querySelector('[data-fallback]').hidden=false;root.querySelector('[data-current-indicator]')?.setAttribute('hidden','');});
  stage.append(canvas);video.pause();video.hidden=true;controls.hidden=false;root.querySelector('[data-fallback]').hidden=true;
  setPlaying(playing);setOrbit(12);resize();raf=requestAnimationFrame(frame);
  return {scene,camera,renderer,invalidate:()=>{dirty=true},setPlaying, get playing(){return playing}};
}
