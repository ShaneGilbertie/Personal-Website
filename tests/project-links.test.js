import test from 'node:test';
import assert from 'node:assert/strict';
import {revealProjectHash} from '../src/navigation/project-links.js';
test('project deep link opens only the selected project', () => {
  const items = {
    'project-scudem': {open:false,matches:s=>s==='details.project-entry'},
    'project-nbody': {open:false,matches:s=>s==='details.project-entry'},
    'research': {open:false,matches:()=>false},
  };
  const doc={getElementById:id=>items[id]};
  assert.equal(revealProjectHash('#project-nbody',doc),items['project-nbody']);
  assert.equal(items['project-nbody'].open,true);
  assert.equal(items['project-scudem'].open,false);
  assert.equal(revealProjectHash('#research',doc),null);
  assert.equal(revealProjectHash('#%bad',doc),null);
  assert.equal(revealProjectHash('',doc),null);
});
