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

test('academic, recognition and about links reveal the intended group only', () => {
  const academic={open:false},recognition={open:false},about={open:false};
  const group=parent=>({open:false,matches:s=>s==='details.project-entry',closest:s=>s==='details.section-folder'?parent:null});
  const items={
    'academic-presentations':group(academic),
    'academic-skills':group(academic),
    'recognition-honors':group(recognition),
    'recognition-leadership':group(recognition),
    academic:{matches:()=>false,querySelector:()=>academic},
    recognition:{matches:()=>false,querySelector:()=>recognition},
    about:{matches:()=>false,querySelector:()=>about},
  };
  const doc={getElementById:id=>items[id]};
  assert.equal(revealProjectHash('#academic-skills',doc),items['academic-skills']);
  assert.equal(academic.open,true);
  assert.equal(items['academic-skills'].open,true);
  assert.equal(items['academic-presentations'].open,false);
  assert.equal(recognition.open,false);
  assert.equal(revealProjectHash('#recognition',doc),items.recognition);
  assert.equal(recognition.open,true);
  assert.equal(items['recognition-honors'].open,false);
  assert.equal(revealProjectHash('#recognition-honors',doc),items['recognition-honors']);
  assert.equal(items['recognition-honors'].open,true);
  assert.equal(items['recognition-leadership'].open,false);
  assert.equal(revealProjectHash('#about',doc),items.about);
  assert.equal(about.open,true);
});
