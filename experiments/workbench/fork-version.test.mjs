import test from 'node:test';
import assert from 'node:assert/strict';
import {parseChangelog} from './whats-new.mjs';

test('fork prerelease notes remain separate from upstream releases',()=>{
 const notes=parseChangelog('## 0.1.0-beta.1 - Fork beta\n\n- Fork changes\n\n## 2.7.35 - Upstream\n\n- Earlier changes');
 assert.deepEqual(notes.map(x=>x.version),['0.1.0-beta.1','2.7.35']);
 assert.equal(notes[0].title,'Fork beta');
 assert.equal(notes[0].blocks.length,1);
});
