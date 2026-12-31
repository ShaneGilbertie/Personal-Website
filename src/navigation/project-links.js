// Open only the specifically linked project. Other entries remain independent.
export function revealProjectHash(hash, doc) {
  let id;
  try { id = decodeURIComponent(hash.replace(/^#/, '')); } catch { return null; }
  if (!id) return null;
  const target = doc.getElementById(id);
  if (!target?.matches('details.project-entry')) return null;
  target.open = true;
  return target;
}
