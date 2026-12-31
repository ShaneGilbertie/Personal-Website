// Reveal a linked group or project without changing unrelated entries.
export function revealProjectHash(hash, doc) {
  let id;
  try { id = decodeURIComponent(hash.replace(/^#/, '')); } catch { return null; }
  if (!id) return null;
  const target = doc.getElementById(id);
  if (!target) return null;
  if (target.matches('details.project-entry')) {
    const parent=target.closest('details.section-folder');
    if(parent)parent.open=true;
    target.open=true;
    return target;
  }
  if(id==='research'||id==='projects'){
    const folder=target.querySelector('details.section-folder');
    if(folder){folder.open=true;return target;}
  }
  return null;
}
