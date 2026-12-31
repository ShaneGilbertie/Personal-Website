import test from 'node:test';
import assert from 'node:assert/strict';
import {normalizeOffset, adjacentOffset} from '../src/gallery/loop.js';
test('filmstrip wraps smoothly in both directions',()=>{
  assert.equal(normalizeOffset(1500,1500),0);
  assert.equal(normalizeOffset(1510,1500),10);
  assert.deepEqual(adjacentOffset(0,300,1500,-1),{start:1500,target:1200});
  assert.deepEqual(adjacentOffset(1200,300,1500,1),{start:1200,target:1500});
  assert.deepEqual(adjacentOffset(600,300,1500,1),{start:600,target:900});
  assert.deepEqual(adjacentOffset(600,300,1500,-1),{start:600,target:300});
  assert.deepEqual(adjacentOffset(0,0,0,1),{start:0,target:0});
});
