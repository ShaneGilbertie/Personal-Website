import test from 'node:test';
import assert from 'node:assert/strict';
import {normalizeOffset, advanceOffset, adjacentOffset} from '../src/gallery/loop.js';
test('filmstrip wraps smoothly in both directions without snapping',()=>{
  assert.equal(normalizeOffset(1500,1500),0);
  assert.equal(normalizeOffset(1510,1500),10);
  assert.deepEqual(adjacentOffset(0,300,1500,-1),{start:1500,target:1200});
  assert.deepEqual(adjacentOffset(1200,300,1500,1),{start:1200,target:1500});
  assert.deepEqual(adjacentOffset(623.5,300,1500,1),{start:623.5,target:923.5});
  assert.deepEqual(adjacentOffset(623.5,300,1500,-1),{start:623.5,target:323.5});
  assert.deepEqual(adjacentOffset(50,300,1500,-1),{start:1550,target:1250});
  assert.deepEqual(adjacentOffset(0,0,0,1),{start:0,target:0});
});
test('continuous filmstrip motion retains fractional offsets and refresh-rate independence',()=>{
  const cycle=1500;
  const near=advanceOffset(1499.6,1000/60,cycle);
  assert.ok(Math.abs(near-.4)<1e-9);
  const simulate=fps=>{
    let pos=120;
    for(let i=0;i<fps*5;i++)pos=advanceOffset(pos,1000/fps,cycle);
    return pos;
  };
  for(const fps of [30,60,120])assert.ok(Math.abs(simulate(fps)-360)<1e-8);
});
