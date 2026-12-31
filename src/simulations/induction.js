import * as THREE from 'three';
import {linkedFlux,inducedEMF,stepRL,COIL_RADIUS,COIL_HALF_LENGTH,TRAVEL} from './physics.js';
import {COLORS,createViewport,dotTexture,disposeGroup} from './viewport.js';

function labelTexture(text){
  const c=document.createElement('canvas');c.width=c.height=128;
  const x=c.getContext('2d');x.font='bold 76px system-ui';x.textAlign='center';x.textBaseline='middle';x.fillStyle='#ffe5c9';x.fillText(text,64,67);
  return new THREE.CanvasTexture(c);
}
class Winding extends THREE.Curve{
  constructor(turns){super();this.turns=turns;}
  getPoint(t,target=new THREE.Vector3()){
    const a=t*Math.PI*2*this.turns;
    return target.set(-COIL_HALF_LENGTH+2*COIL_HALF_LENGTH*t,COIL_RADIUS*Math.cos(a),COIL_RADIUS*Math.sin(a));
  }
}
export function mountInduction(root){
  const turns=root.querySelector('[data-turns]'),speed=root.querySelector('[data-magnet-speed]'),moment=root.querySelector('[data-moment]');
  const fieldToggle=root.querySelector('[data-field-lines]'),status=root.querySelector('[data-induction-status]');
  const viewport=createViewport(root,{onFrame:animate});
  const scene=viewport.scene;
  scene.add(new THREE.AmbientLight(0xe8dcf3,1.8));
  const key=new THREE.DirectionalLight(0xffe5c9,3.0);key.position.set(2,4,5);scene.add(key);
  const fill=new THREE.DirectionalLight(0xc9a5fc,1.7);fill.position.set(-4,-2,-3);scene.add(fill);
  const coil=new THREE.Group(),magnet=new THREE.Group(),field=new THREE.Group(),markers=new THREE.Group();
  scene.add(coil,magnet,field,markers);
  const wireMat=new THREE.MeshStandardMaterial({color:0xb76b42,metalness:.67,roughness:.32,emissive:0xb15e24,emissiveIntensity:.18});
  let wireMesh,curve,phase=0,current=0,flowPhase=0,readoutTime=0;
  const glow=dotTexture();
  function magnetHalf(x,hex,label){
    const mat=new THREE.MeshStandardMaterial({color:hex,roughness:.31,metalness:.23,emissive:hex,emissiveIntensity:.05});
    const mesh=new THREE.Mesh(new THREE.BoxGeometry(.57,.58,.58),mat);mesh.position.x=x;magnet.add(mesh);
    const edges=new THREE.LineSegments(new THREE.EdgesGeometry(mesh.geometry),new THREE.LineBasicMaterial({color:COLORS.cream,transparent:true,opacity:.39}));
    mesh.add(edges);
    const labelMat=new THREE.MeshBasicMaterial({map:labelTexture(label),transparent:true,depthWrite:false});
    for(let k=0;k<4;k++){
      const a=k*Math.PI/2;
      const panel=new THREE.Mesh(new THREE.PlaneGeometry(.31,.31),labelMat);
      panel.position.set(x,.294*Math.sin(a),.294*Math.cos(a));panel.rotation.x=-a;magnet.add(panel);
    }
  }
  magnetHalf(-.288,0x735096,'S');magnetHalf(.288,0xbd6843,'N');
  // Dipole field-line surfaces (point-dipole approximation); thin, translucent,
  // depth-tested lines stay behind the opaque coil and magnet when appropriate.
  for(const c of [1.15,1.75,2.55,3.35]){
    for(let azimuth=0;azimuth<8;azimuth++){
      const phi=azimuth*Math.PI/4,points=[];
      for(let k=0;k<=160;k++){
        const theta=.10+(Math.PI-.20)*k/160;
        const r=c*Math.sin(theta)**2;
        const x=r*Math.cos(theta),y=r*Math.sin(theta)*Math.cos(phi),z=r*Math.sin(theta)*Math.sin(phi);
        if(Math.abs(x)<.58&&Math.abs(y)<.30&&Math.abs(z)<.30)continue;
        points.push(new THREE.Vector3(x,y,z));
      }
      const line=new THREE.Line(new THREE.BufferGeometry().setFromPoints(points),new THREE.LineBasicMaterial({color:COLORS.purple,transparent:true,opacity:.28,depthTest:true,depthWrite:false}));
      line.renderOrder=2;field.add(line);
    }
  }
  const markersArr=[];
  for(let k=0;k<14;k++){
    const spr=new THREE.Sprite(new THREE.SpriteMaterial({map:glow,color:COLORS.cream,transparent:true,depthWrite:false,depthTest:true,blending:THREE.AdditiveBlending}));
    spr.scale.setScalar(.135);spr.renderOrder=3;markers.add(spr);markersArr.push(spr);
  }
  function rebuild(){
    // Render opaque continuous copper wire with a genuine depth buffer. Field
    // lines cannot wash out the coil, and the magnet sits inside its bore.
    if(wireMesh){wireMesh.geometry.dispose();coil.remove(wireMesh)}
    const n=Number(turns.value);curve=new Winding(n);
    wireMesh=new THREE.Mesh(new THREE.TubeGeometry(curve,n*35,.028,8,false),wireMat);
    coil.add(wireMesh);viewport.invalidate();
  }
  function animate(dt){
    const factor=Number(speed.value),n=Number(turns.value),m=Number(moment.value),w=2*Math.PI/12*factor;
    if(dt>0){
      const sub=Math.max(1,Math.ceil(dt*180)),h=dt/sub;
      for(let k=0;k<sub;k++){
        const mid=phase+w*h/2,x=-TRAVEL*Math.cos(mid),v=TRAVEL*w*Math.sin(mid);
        current=stepRL(current,inducedEMF(x,v,n,m),h);phase=(phase+w*h)%(2*Math.PI);
        flowPhase=(flowPhase+current*1000*h)%1;
      }
      readoutTime+=dt;
    }
    const x=-TRAVEL*Math.cos(phase),v=TRAVEL*w*Math.sin(phase),emf=inducedEMF(x,v,n,m);
    magnet.position.x=field.position.x=x;
    field.visible=fieldToggle.checked;
    // Marker brightness follows current magnitude. Their signed phase moves
    // continuously, so they stop/reverse without teleporting at a zero crossing.
    const strength=Math.min(1,Math.abs(current)/.00002);
    wireMat.emissiveIntensity=.15+.45*strength;
    markersArr.forEach((spr,j)=>{
      spr.visible=strength>.025;
      const u=((j/markersArr.length+flowPhase)%1+1)%1;
      spr.position.copy(curve.getPoint(u));spr.material.opacity=.2+.8*strength;
    });
    if(readoutTime>.09||dt===0){
      status.textContent='Linked flux '+(linkedFlux(x,n,m)*1e6).toFixed(1)+' µWb · EMF '+(emf*1e6).toFixed(1)+' µV · Current '+(current*1e6).toFixed(1)+' µA';
      readoutTime=0;
    }
  }
  turns.addEventListener('change',()=>{rebuild();current=0});
  for(const el of [speed,moment,fieldToggle])el.addEventListener('input',()=>viewport.invalidate());
  root.querySelector('[data-restart]').addEventListener('click',()=>{phase=0;current=0;flowPhase=0;viewport.invalidate()});
  rebuild();
}
