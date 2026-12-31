// A filmstrip's repeated set begins one cycle-width after the original set.
export function normalizeOffset(offset, cycle) {
  if (!Number.isFinite(cycle) || cycle <= 0) return 0;
  return ((offset % cycle) + cycle) % cycle;
}

// Snap to the adjacent card; from the first card, moving backward starts at
// the equivalent position in the repeated set so the transition is seamless.
export function adjacentOffset(offset, step, cycle, direction) {
  if (step <= 0 || cycle <= 0) return {start: 0, target: 0};
  const current = normalizeOffset(offset, cycle);
  const index = Math.round(current / step);
  const count = Math.max(1, Math.round(cycle / step));
  const canonical = index % count;
  if (direction < 0 && canonical === 0) return {start: cycle, target: cycle - step};
  return {start: current, target: Math.max(0, (canonical + (direction < 0 ? -1 : 1)) * step)};
}
