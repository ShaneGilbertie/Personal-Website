import assert from 'node:assert/strict';
import {test} from 'node:test';
import * as P from '../src/simulations/project-physics.js';
test('curated project kernels: pendulum matrix and energy, softened gravity and momentum',()=>{
const close=(a,b,t=1e-9)=>assert.ok(Math.abs(a-b)<t,`${a} vs ${b}`);
close(P.pendulumRhs([0.4,0],[2],[1.5])[1],-9.81/1.5*Math.sin(0.4));
assert.deepEqual(P.pendulumTerms([0,0],[0,0],[1,1],[1,1]).A,[[2,1],[1,1]]);
let y=[.2,-.1,.15,0,.1,-.05], m=[1,1.2,.8], l=[1,.9,1.1], e=P.pendulumEnergy(y,m,l);
for(let i=0;i<1000;i++)y=P.rk4(y,.005,z=>P.pendulumRhs(z,m,l));
close(P.pendulumEnergy(y,m,l),e,2e-6);
let b=[{m:1,r:[-1,0,0],v:[0,.3,0]},{m:1,r:[1,0,0],v:[0,-.3,0]}], a=P.acceleration(b);
close(a[0][0],-a[1][0]);close(a[0][0],2/Math.pow(5,1.5));
e=P.nbodyEnergy(b);
for(let i=0;i<2000;i++)P.verlet(b,.01);
close(P.nbodyEnergy(b),e,1e-4);
close(b[0].r[0]+b[1].r[0],0);
});
