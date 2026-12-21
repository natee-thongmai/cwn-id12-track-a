import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFile } from 'node:fs/promises';
import { spawn } from 'node:child_process';
import { mockParse, mockHttpStatus } from './mock-rules.mjs';
import { makeRules, RULES } from '../web/lib/rules.mjs';
import { BUG_OVERRIDES } from '../web/lib/bug-rules.mjs';

test('mock vectors', async () => {
  const vectors = JSON.parse(await readFile(new URL('../../test/vectors/rules-vectors.json', import.meta.url)));
  for (const v of vectors.vectors.filter(v => v.scope === 'mock')) {
    const f = {mock_parse:mockParse, mock_http_status:mockHttpStatus}[v.fn];
    assert.ok(f, v.fn); assert.deepEqual(f(...v.args), v.expect, v.id);
  }
});
test('bug mode boundary overrides', () => {
  const r=makeRules(BUG_OVERRIDES);
  assert.equal(RULES.decideStatus({car:16,bus:0,truck:0},640,640),'WARN');
  assert.equal(r.decideStatus({car:16,bus:0,truck:0},640,640),'OK');
  assert.equal(RULES.decideStatus({car:6,bus:4,truck:0},640,640),'OK');
  assert.equal(r.decideStatus({car:6,bus:4,truck:0},640,640),'WARN');
  assert.equal(RULES.g6Check(199,1,false).ok,true);
  assert.deepEqual(r.g6Check(199,1,false),{ok:false,http:429,retry_after:60});
  assert.deepEqual(Object.keys(BUG_OVERRIDES).sort(),['g6Check','r1','r2']);
});
test('mock HTTP service', async t => {
  const port=19000+Math.floor(Math.random()*10000);
  const child=spawn(process.execPath,[new URL('./server.mjs',import.meta.url).pathname],{env:{...process.env,MOCK_PORT:String(port),MOCK_DELAY_MS:'30',AI_API_KEY:'test',STUDENT_TAG:'test'}});
  t.after(()=>child.kill());
  const base=`http://127.0.0.1:${port}`;
  let ready=false; for(let i=0;i<50;i++){try {if((await fetch(base+'/health')).ok){ready=true;break;}}catch{} await new Promise(r=>setTimeout(r,20));} assert.ok(ready);
  async function request(name,attempt) { const f=new FormData(); f.append('file',new Blob(['data']),name); return fetch(base+'/predict',{method:'POST',headers:{authorization:'Bearer test','X-Attempt':String(attempt)},body:f}); }
  const start=Date.now(); assert.equal((await request('poison.jpg',1)).status,500); assert.ok(Date.now()-start>=25);
  assert.equal((await request('fail2.jpg',1)).status,500); assert.equal((await request('fail2.jpg',2)).status,500);
  const response=await request('c6_b4_t0_fail2.jpg',3); assert.equal(response.status,200);
  const data=await response.json(); assert.equal(data.raw.boxes.length,11); assert.equal(data.raw.boxes.filter(x=>x.cls==='bus').length,4);
});
