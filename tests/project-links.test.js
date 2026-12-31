import test from 'node:test';
import assert from 'node:assert/strict';
import {revealProjectHash} from '../src/navigation/project-links.js';
test('a project deep link opens its parent folder and only the selected project', () => {
  const projects={open:false},research={open:false};
  const entry=()=>({open:false,matches:s=>s==='details.project-entry',closest:s=>s==='details.section-folder'?projects:null});
  const items={
    'project-scudem':entry(),
    'project-nbody':entry(),
    'research':{matches:()=>false,querySelector:()=>research},
    'projects':{matches:()=>false,querySelector:()=>projects},
  };
  const doc={getElementById:id=>items[id]};
  assert.equal(revealProjectHash('#project-nbody',doc),items['project-nbody']);
  assert.equal(items['project-nbody'].open,true);
  assert.equal(items['project-scudem'].open,false);
  assert.equal(projects.open,true);
  assert.equal(research.open,false);
  assert.equal(revealProjectHash('#research',doc),items.research);
  assert.equal(research.open,true);
  assert.equal(revealProjectHash('#%bad',doc),null);
  assert.equal(revealProjectHash('',doc),null);
});
