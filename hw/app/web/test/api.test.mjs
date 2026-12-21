import { test } from 'node:test';
import assert from 'node:assert/strict';
import { spawn } from 'node:child_process';
import { createServer } from 'node:http';
import { setTimeout as sleep } from 'node:timers/promises';

// Run against a disposable PostgreSQL database: the reset endpoint deletes its data.
test('API authentication, validation, isolation, reporting and dispatcher', {skip: !process.env.DATABASE_URL || !process.env.SEED_PASSWORD}, async t => {
  const mock = createServer((req, res) => {
    req.resume(); req.on('end', () => {res.writeHead(200, {'content-type':'application/json','x-upstream':'127.0.0.1:8101','x-request-id':'test-request'});res.end(JSON.stringify({raw:{boxes:[],conf_threshold:0.25,imgsz:640}}));});
  });
  await new Promise(resolve => mock.listen(0,'127.0.0.1',resolve));
  const probe = createServer(); await new Promise(resolve=>probe.listen(0,'127.0.0.1',resolve)); const port=probe.address().port; await new Promise(resolve=>probe.close(resolve));
  const key='local-test-key', secret='local-test-session';
  const child=spawn(process.execPath,['server.mjs'],{cwd:new URL('..', import.meta.url),env:{...process.env,PORT:String(port),NEXT_DISABLED:'1',ENABLE_TEST_API:'1',TEST_KEY:key,SESSION_SECRET:secret,AI_BASE_URL:`http://127.0.0.1:${mock.address().port}`,DISPATCH_POLL_MS:'20',RETRY_BACKOFF_MS:'1'}});
  let stderr='';child.stderr.on('data',x=>stderr+=x);t.after(async()=>{child.kill();mock.close();});
  const base=`http://127.0.0.1:${port}`;
  async function request(path,opts={}) {const r=await fetch(base+path,opts);const type=r.headers.get('content-type')||'';return {r,body:type.includes('application/json')?await r.json():await r.text()};}
  let ready=false;for(let i=0;i<100;i++){try{if((await request('/api/health')).body.status==='ok'){ready=true;break;}}catch{}await sleep(100);}assert.ok(ready,stderr);
  const post=(body,headers={})=>({method:'POST',headers:{'content-type':'application/json',...headers},body:JSON.stringify(body)});
  assert.equal((await request('/api/test/reset',{method:'POST'})).r.status,403);
  assert.equal((await request('/api/test/reset',{method:'POST',headers:{'x-test-key':key}})).r.status,200,stderr);
  const users={};for(const name of ['staff1','staff2','reviewer1','admin1']){const x=await request('/api/login',post({username:name,password:process.env.SEED_PASSWORD}));assert.equal(x.r.status,200);users[name]=x.r.headers.get('set-cookie').split(';')[0];}
  const auth=name=>({cookie:users[name]});
  assert.equal((await request('/api/items')).r.status,401);
  assert.equal((await request('/api/items',{headers:auth('admin1')})).r.status,403);
  assert.equal((await request('/api/report',{headers:auth('staff1')})).r.status,403);
  assert.equal((await request('/api/test/dispatcher',post({paused:true},{'x-test-key':key}))).body.paused,true);
  const png=Buffer.alloc(24);Buffer.from('89504e470d0a1a0a','hex').copy(png);png.writeUInt32BE(640,16);png.writeUInt32BE(640,20);
  async function submit(name,n,urgent=false,data=png,filename='a.png') {const form=new FormData();form.set('urgent',String(urgent));for(let i=0;i<n;i++)form.append('files',new Blob([data],{type:'image/png'}),filename);return request('/api/batches',{method:'POST',headers:auth(name),body:form});}
  assert.equal((await submit('staff1',0)).body.error,'G1_EMPTY');
  assert.equal((await submit('staff1',31)).body.error,'G1_TOO_MANY');
  assert.equal((await submit('staff1',6,true)).body.error,'G3_URGENT_LIMIT');
  assert.equal((await submit('staff1',1,false,Buffer.from('invalid'))).body.error,'G2_TYPE');
  const first=await submit('staff1',1);assert.equal(first.r.status,201);
  assert.equal((await request('/api/items',{headers:auth('staff2')})).body.items.length,0);
  for(let i=0;i<6;i++)assert.equal((await submit('staff1',30)).r.status,201);
  assert.equal((await submit('staff1',19)).r.status,201);
  const full=await submit('staff1',1);assert.equal(full.r.status,429);assert.equal(full.r.headers.get('retry-after'),'60');
  assert.equal((await submit('staff1',1,true)).r.status,201);
  await request('/api/test/reset',{method:'POST',headers:{'x-test-key':key}});
  const item=await submit('staff1',1);let done;for(let i=0;i<100;i++){done=(await request('/api/items',{headers:auth('staff1')})).body.items[0];if(done?.status==='OK')break;await sleep(50);}assert.equal(done.status,'OK');assert.equal(done.attempts,1);assert.equal(done.seq,1);
  const endpoint=`/api/items/${item.body.items[0].id}/override`;
  assert.equal((await request(endpoint,post({status:'WARN',reason:'short'},auth('reviewer1')))).body.error,'G8_REASON_SHORT');
  const change=await request(endpoint,post({status:'WARN',reason:'corrected result'},auth('reviewer1')));assert.equal(change.body.item.original_status,'OK');assert.equal(change.body.item.status,'WARN');
  const report=await request('/api/report',{headers:auth('reviewer1')});assert.equal(report.body.rows[0].warn,1);assert.equal(report.body.rows[0].ok_rate,'0.0');
  const csv=await request('/api/report.csv',{headers:auth('reviewer1')});assert.match(csv.body,/^date,unit,total,ok,warn,alert,invalid,error,ok_rate\n/);
  const tel=await request('/api/telemetry',{headers:auth('admin1')});assert.equal(tel.body.upstreams[0].state,'up');assert.equal(tel.body.upstreams[0].count,1);
  assert.equal((await request('/api/build')).body.tag,'hw-12a-xxxxxx');
});
