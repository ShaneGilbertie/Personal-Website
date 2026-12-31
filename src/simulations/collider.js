import * as THREE from 'three';
import { collisionEvent,trackPosition } from './physics.js';
import { COLORS,createViewport,dotTexture,disposeGroup } from './viewport.js';

const CYCLE=6.5,HIT=1.8,MAX_CT=13.5,SAMPLES=112;
export function mountCollider(root){
  const pairs=root.querySelector('[data-pairs]');
  const pions=root.querySelector('[data-pions]');
  const field=root.querySelector('[data-field]');
  const speed=root.querySelector('[data-speed]');
  const status=root.querySelector('[data-event-status]');
  const group=new THREE.Group();
  let t=0,seed=Math.floor(Math.random()*0xffffffff),number=0,tracks=[],beams=[],vertices=[];
  const texture=dotTexture();
  const vertexGlow=new THREE.Group();
  const headsGeometry=new THREE.BufferGeometry();
  const headsMaterial=new THREE.PointsMaterial({color:0xffffff,size:.12,map:texture,transparent:true,opacity:1,depthWrite:false,blending:THREE.AdditiveBlending,vertexColors:true});
  const heads=new THREE.Points(headsGeometry,headsMaterial);heads.frustumCulled=false;
  const viewport=createViewport(root,{bloom:true,onFrame:animate});
  viewport.scene.add(group,heads,vertexGlow);
  function sprite(color,scale){
    const s=new THREE.Sprite(new THREE.SpriteMaterial({map:texture,color,transparent:true,depthWrite:false,blending:THREE.AdditiveBlending}));
    s.scale.setScalar(scale);return s;
  }
  function rebuild(advance=true){
    if(advance){seed=(seed+0x9e3779b9)>>>0;number++}
    disposeGroup(group);disposeGroup(vertexGlow);tracks=[];beams=[];vertices=[];
    const n=Number(pairs.value),pp=Number(pions.value),B=Number(field.value);
    for(let j=0;j<n;j++){
      const v=[(j-(n-1)/2)*.44,Math.sin(j*2.4)*.07,Math.cos(j*2.4)*.08];
      const event=collisionEvent({seed:(seed+j*827)>>>0,pionPairs:pp,energy:56});
      const vertex=sprite(COLORS.cream,1.1);vertex.position.set(...v);vertex.material.opacity=0;vertexGlow.add(vertex);vertices.push(vertex);
      for(let k=0;k<event.particles.length;k++){
        const particle=event.particles[k];const coords=[];
        for(let i=0;i<SAMPLES;i++){
          const p=trackPosition(particle,MAX_CT*i/(SAMPLES-1),B);
          if(i>1&&(Math.abs(p[0])>8.8||Math.hypot(p[1],p[2])>5.2))break;
          coords.push(p[0]+v[0],p[1]+v[1],p[2]+v[2]);
        }
        const geometry=new THREE.BufferGeometry();geometry.setAttribute('position',new THREE.Float32BufferAttribute(coords,3));geometry.setDrawRange(0,0);
        const col=new THREE.Color(particle.charge<0?COLORS.purple:COLORS.copper).lerp(new THREE.Color(particle.charge<0?COLORS.cream:COLORS.amber),.15+.58*(k%5)/4);
        if(k<2)col.set(COLORS.cream);
        const mat=new THREE.LineBasicMaterial({color:col,transparent:true,opacity:.8,depthWrite:false,blending:THREE.AdditiveBlending});
        const line=new THREE.Line(geometry,mat);line.frustumCulled=false;group.add(line);
        tracks.push({line,col,coords});
      }
      for(const side of [-1,1]){
        const beam=sprite(side<0?COLORS.purple:COLORS.amber,.48);group.add(beam);
        const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(new Float32Array(6),3));
        const line=new THREE.Line(g,new THREE.LineBasicMaterial({color:side<0?COLORS.purple:COLORS.amber,transparent:true,opacity:.88,depthWrite:false,blending:THREE.AdditiveBlending}));line.frustumCulled=false;group.add(line);
        beams.push({beam,line,side,v});
      }
    }
    headsGeometry.setAttribute('position',new THREE.BufferAttribute(new Float32Array(tracks.length*3),3));
    const colors=new Float32Array(tracks.length*3);tracks.forEach((o,j)=>o.col.clone().lerp(new THREE.Color(COLORS.cream),.65).toArray(colors,j*3));
    headsGeometry.setAttribute('color',new THREE.BufferAttribute(colors,3));headsGeometry.setDrawRange(0,0);
    status.textContent='Event '+number+' · '+(2*n)+' incoming protons · '+tracks.length+' outgoing charged particles';
    t=0;viewport.invalidate();
  }
  function animate(dt){
    t+=dt*Number(speed.value);
    if(t>=CYCLE)rebuild();
    const before=t<HIT;const fade=Math.min(1,Math.max(0,(CYCLE-t)/1.1));
    for(const {beam,line,side,v} of beams){
      beam.visible=line.visible=before;
      if(before){
        const x=v[0]+side*(HIT-t)*7.3;
        beam.position.set(x,v[1],v[2]);beam.material.opacity=Math.min(1,t*5+.15);
        const a=line.geometry.attributes.position;a.setXYZ(0,x+side*2.8,v[1],v[2]);a.setXYZ(1,x,v[1],v[2]);a.needsUpdate=true;
      }
    }
    const ct=Math.min(MAX_CT,Math.max(0,t-HIT)*4.8);
    const drawCount=Math.max(0,Math.floor(ct/MAX_CT*(SAMPLES-1))+1);
    let active=0;
    for(const {line,col,coords} of tracks){
      const count=Math.min(coords.length/3,drawCount);
      line.visible=!before&&count>1;line.material.opacity=.75*fade;
      line.geometry.setDrawRange(0,count);
      if(!before&&count>1){
        const a=headsGeometry.attributes.position;const c=headsGeometry.attributes.color;
        a.setXYZ(active,coords[(count-1)*3],coords[(count-1)*3+1],coords[(count-1)*3+2]);
        const cc=col.clone().lerp(new THREE.Color(COLORS.cream),.60);
        c.setXYZ(active,cc.r,cc.g,cc.b);active++;
      }
    }
    headsGeometry.attributes.position.needsUpdate=true;headsGeometry.attributes.color.needsUpdate=true;
    headsGeometry.setDrawRange(0,active);headsMaterial.opacity=fade;
    for(const sprite of vertices){
      const pulse=before?0:Math.exp(-(t-HIT)*7);
      sprite.visible=!before;sprite.material.opacity=.32*fade+.68*pulse;sprite.scale.setScalar(.33+1.15*pulse);
    }
  }
  for(const el of [pairs,pions,field])el.addEventListener('change',()=>rebuild());
  root.querySelector('[data-new-event]').addEventListener('click',()=>{rebuild();viewport.setPlaying(true)});
  root.querySelector('[data-replay]').addEventListener('click',()=>{t=0;viewport.invalidate()});
  rebuild();
}
