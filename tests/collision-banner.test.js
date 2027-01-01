import test from 'node:test';
import assert from 'node:assert/strict';
import {makeBannerEvent} from '../src/simulations/collision-banner.js';
test('banner uses reproducible finite trajectories with new events for new seeds',()=>{
  const a=makeBannerEvent(17),b=makeBannerEvent(18);
  assert.deepEqual(a,makeBannerEvent(17));
  assert.notDeepEqual(a,b);
  assert.ok(a.length>=46 && a.length<=70);
  for(const t of a) {
    assert.equal(t.points.length,105);
    assert.ok(t.points.flat().every(Number.isFinite));
    assert.ok(t.points[0].every(x=>x===0));
  }
});
