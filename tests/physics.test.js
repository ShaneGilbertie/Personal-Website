import test from 'node:test';
import assert from 'node:assert/strict';
import {collisionEvent,trackPosition,linkedFlux,inducedEMF,stepRL,R,L} from '../src/simulations/physics.js';
const near=(a,b,t=1e-8)=>assert.ok(Math.abs(a-b)<t,`${a} differs from ${b}`);
test('generated collision events conserve energy, momentum and electric charge',()=>{
  for(const seed of [5,21,155,259])for(const pionPairs of [8,16,24,32]){
    const e=collisionEvent({seed,pionPairs,energy:56});
    near(e.particles.reduce((s,p)=>s+p.E,0),56);
    for(let j=0;j<3;j++)near(e.particles.reduce((s,p)=>s+p.p[j],0),0);
    assert.equal(e.particles.reduce((s,p)=>s+p.charge,0),2);
    assert.equal(e.particles.length,2+2*pionPairs);
  }
});
test('zero field produces ballistic motion and helix starts at p/E',()=>{
  const event=collisionEvent({seed:10,pionPairs:16});
  for(const p of event.particles){
    const zero=trackPosition(p,2,0),finite=trackPosition(p,1e-5,3.8);
    for(let j=0;j<3;j++) {near(zero[j],2*p.p[j]/p.E);near(finite[j]/1e-5,p.p[j]/p.E,5e-5);}
  }
});
test('Faraday EMF matches the flux derivative and reverses with velocity',()=>{
  for(const x of [-2.1,-.5,1.7])for(const n of [10,24,30]){
    const v=.9,m=4.6,h=1e-5;
    near(inducedEMF(x,v,n,m),-(linkedFlux(x+h*v,n,m)-linkedFlux(x-h*v,n,m))/(2*h),1e-11);
    near(inducedEMF(x,v,n,m),-inducedEMF(x,-v,n,m),1e-12);
  }
});
test('RL midpoint update is stable and relaxes to emf/R',()=>{
  near(stepRL(0,1e-6,L/R),1e-6/R*(1-Math.exp(-1)),1e-12);
  near(stepRL(4,0,100),0,1e-12);
});
