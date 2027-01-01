// A filmstrip's repeated set begins one cycle-width after the original set.
export function normalizeOffset(offset, cycle) {
  if (!Number.isFinite(cycle) || cycle <= 0) return 0;
  return ((offset % cycle) + cycle) % cycle;
}

// Constant-speed movement uses elapsed wall time, rather than card snapping.
export function advanceOffset(offset, elapsedMs, cycle, speed=48) {
  return normalizeOffset(offset + Math.max(0,elapsedMs)*speed/1000, cycle);
}

// Shift by one card from the current location, wrapping via the equivalent copy.
export function adjacentOffset(offset, step, cycle, direction) {
  if (step <= 0 || cycle <= 0) return {start: 0, target: 0};
  let start = normalizeOffset(offset, cycle);
  if(direction < 0 && start < step) start+=cycle;
  return {start,target:start+(direction<0?-step:step)};
}
