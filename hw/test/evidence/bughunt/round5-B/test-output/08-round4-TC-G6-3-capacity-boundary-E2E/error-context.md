# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: 08-round4.spec.mjs >> TC-G6-3 capacity boundary @E2E
- Location: hw/test/e2e/tests/08-round4.spec.mjs:28:30

# Error details

```
Error: expect(received).toBe(expected) // Object.is equality

Expected: 201
Received: 429
```

# Test source

```ts
  1  | import { test, expect, loginUI, submitUI, overrideUI, rowData, allRows, waitRowsFinal, consolePage } from '../lib/fixture.mjs';
  2  | import { file, files, seqNames, sleep, psql, nginxLog } from '../lib/env.mjs';
  3  | import { reset, as, dispatcher, waitFinal, waitPending } from '../lib/api.mjs';
  4  | 
> 5  | const send = async (api, list, urgent=false) => expect((await api.submit(list,urgent)).status).toBe(201);
     |                                                                                                ^ Error: expect(received).toBe(expected) // Object.is equality
  6  | const setupOne = async (name='c5_b0_t0.jpg', kind) => {await reset(); await send(await as('staff1'),[file(name,kind)]); const items=await waitFinal(1); expect(items[0].status).toBe('OK'); return items[0];};
  7  | const ov = (api,id,status,reason='abcdefghij') => api.req('POST',`/api/items/${id}/override`,{json:{status,reason}});
  8  | 
  9  | test.describe('G4',()=>{
  10 |  test.beforeAll(async()=>{ await reset(); await dispatcher(true); const a=await as('staff1'),b=await as('staff2'); await send(a,files(seqNames('c1_b0_t0_n',1,10))); await send(a,files(seqNames('c1_b0_t0_u',1,5)),true); await send(b,files(seqNames('c1_b0_t0_u',6,10)),true); await dispatcher(false); await waitFinal(20); });
  11 |  const ordered=async page=>{await loginUI(page,'reviewer1'); await page.goto('/results'); await expect(page.getByTestId('result-row')).toHaveCount(20); return (await allRows(page)).sort((a,b)=>Number(a.seq)-Number(b.seq));};
  12 |  test('TC-G4-1 four urgent in sequence @E2E',async({page})=>{const r=await ordered(page); expect(r.slice(0,4).map(x=>x.item)).toEqual(seqNames('c1_b0_t0_u',1,4));});
  13 |  test('TC-G4-2 normal after four urgent @E2E',async({page})=>{const r=await ordered(page); expect(r[4].item).toBe('c1_b0_t0_n01.jpg'); expect(r[9].item).toBe('c1_b0_t0_n02.jpg'); let n=0; for(const x of r){n=x.urgent==='true'?n+1:0;expect(n).toBeLessThanOrEqual(4);}});
  14 |  test('TC-G4-4 FIFO and contiguous sequence @E2E',async({page})=>{const r=await ordered(page); expect(r.map(x=>Number(x.seq))).toEqual(Array.from({length:20},(_,i)=>i+1)); expect(r.filter(x=>x.urgent==='true').map(x=>x.item)).toEqual(seqNames('c1_b0_t0_u',1,10)); expect(r.filter(x=>x.urgent==='false').map(x=>x.item)).toEqual(seqNames('c1_b0_t0_n',1,10)); expect(r[11].item).toBe('c1_b0_t0_u10.jpg');expect(r[12].item).toBe('c1_b0_t0_n03.jpg');});
  15 | });
  16 | 
  17 | test.describe('G5',()=>{
  18 |  let initialSeq, finalItems, start, finalAt, logStart;
  19 |  test.beforeAll(async()=>{await reset(); const s=await as('staff1'),v=await as('reviewer1'); logStart=nginxLog().length; start=Date.now(); await send(s,files(['c5_b0_t0_fail2.jpg','c16_b0_t0_fail2.jpg','c5_b0_t0_poison.jpg','c3_b0_t0.jpg'])); while(Date.now()-start<60000){const a=await v.items(); const x=a.find(i=>i.item==='c5_b0_t0_fail2.jpg');if(x?.attempts===1&&x.seq!=null) initialSeq=x.seq;if(a.length===4&&a.every(i=>['OK','WARN','ALERT','INVALID','ERROR'].includes(i.status))){finalItems=a;finalAt=Date.now();break;} await sleep(100);} expect(finalItems).toBeTruthy();});
  20 |  const view=async(page,name)=>{await loginUI(page,'reviewer1');await page.goto('/results');return rowData(page,name);};
  21 |  test('TC-G5-6 seq unchanged during retry @E2E',async({page})=>{const d=await view(page,'c5_b0_t0_fail2.jpg');expect(initialSeq).toBeTruthy();expect(Number(d.seq)).toBe(Number(initialSeq)); expect(new Set(finalItems.map(x=>x.seq)).size).toBe(4);});
  22 |  for(const [id,name,status,attempts] of [['1','c5_b0_t0_fail2.jpg','OK','3'],['2','c16_b0_t0_fail2.jpg','WARN','3'],['4','c3_b0_t0.jpg','OK','1']]) test(`TC-G5-${id} retry outcome @E2E`,async({page})=>{const d=await view(page,name);expect(d.status).toBe(status);expect(d.attempts).toBe(attempts);if(id==='4') expect(finalAt-start).toBeLessThanOrEqual(60000);});
  23 |  test('TC-G5-3 poison no fourth attempt @E2E',async({page})=>{const d=await view(page,'c5_b0_t0_poison.jpg');expect(d.status).toBe('ERROR');expect(d.attempts).toBe('3'); await sleep(10000);expect((await rowData(page,'c5_b0_t0_poison.jpg')).attempts).toBe('3');const id=finalItems.find(x=>x.item==='c5_b0_t0_poison.jpg').id;const ids=psql(`SELECT request_id FROM attempts WHERE item_id=${Number(id)} ORDER BY id`).split('\n');expect(ids).toHaveLength(3);const log=nginxLog().slice(logStart);for(const req of ids) expect(log.split('\n').filter(line=>line.startsWith(req+'|'))).toHaveLength(1);});
  24 |  test('TC-G5-5 submit poison again @E2E',async({page})=>{const before=finalItems.find(x=>x.item==='c5_b0_t0_poison.jpg'); await loginUI(page,'staff1');const r=await submitUI(page,[file('c5_b0_t0_poison.jpg')]);expect(r.http).toBe(201);await waitFinal(5);await page.goto('/results');const rows=page.locator('[data-testid="result-row"][data-item="c5_b0_t0_poison.jpg"]');await expect(rows).toHaveCount(2); const all=await (await as('reviewer1')).items();const hits=all.filter(x=>x.item==='c5_b0_t0_poison.jpg');expect(hits.map(x=>[x.status,x.attempts])).toEqual([['ERROR',3],['ERROR',3]]);expect(hits.find(x=>x.id===before.id).seq).toBe(before.seq);});
  25 | });
  26 | 
  27 | async function queued(n){await reset();await dispatcher(true);const s=await as('staff1');for(let i=0;i<n;i+=30)await send(s,files(seqNames(`c1_b0_t0_q${i}_`,1,Math.min(30,n-i))));return s;}
  28 | for(const id of [1,3,4,5,6]) test(`TC-G6-${id} capacity boundary @${id===4?'API':'E2E'}`,async({page})=>{
  29 |  const n=id===1?180:200, s=await queued(n), admin=await as('admin1');
  30 |  try {
  31 |  if(id===1){await loginUI(page,'admin1');await page.goto('/telemetry');await expect(page.getByTestId('telemetry-pending')).toHaveText('180');await send(s,files(seqNames('c1_b0_t0_add',1,19)));await expect(page.getByTestId('telemetry-pending')).toHaveText('199');}
  32 |  if(id===3){await loginUI(page,'staff1');const before=(await s.items()).length; const api=await s.submit([file('c1_b0_t0_api.jpg')]);expect(api.status).toBe(429);expect(api.body.error).toBe('G6_CAPACITY');expect(api.headers.get('retry-after')).toBe('60');expect(api.body.retry_after).toBe(60);const u=await submitUI(page,[file('c1_b0_t0_ui.jpg')]);expect(u.http).toBe(429);expect(u.code).toBe('G6_CAPACITY');expect(u.text).toContain('60');expect((await s.items()).length).toBe(before);expect((await admin.telemetry()).pending).toBe(200);}
  33 |  if(id===4){const c=await consolePage(page,'TC-G6-4 · 200 + 9');const r=await s.submit(files(seqNames('c1_b0_t0_add',1,9)));await c.log(`HTTP ${r.status}; Retry-After ${r.headers.get('retry-after')}`);expect(r.status).toBe(429);expect(r.headers.get('retry-after')).toBe('120');}
  34 |  if(id===5){await loginUI(page,'staff1');const r=await submitUI(page,files(seqNames('c1_b0_t0_u',1,5)),{urgent:true});expect(r.http).toBe(201);await page.goto('/results');for(const name of seqNames('c1_b0_t0_u',1,5))expect((await rowData(page,name)).urgent).toBe('true');expect((await admin.telemetry()).pending).toBe(200);}
  35 |  if(id===6){await send(s,files(seqNames('c1_b0_t0_u',1,5)),true);await loginUI(page,'admin1');await page.goto('/telemetry');await dispatcher(false);await waitPending(0,120000);await expect(page.getByTestId('telemetry-pending')).toHaveText('0');await loginUI(page,'staff1');const r=await submitUI(page,[file('c1_b0_t0_after.jpg')]);expect(r.http).toBe(201);}
  36 |  }finally{await reset();await dispatcher(false);}
  37 | });
  38 | 
  39 | for(const [id,reason,ok] of [[1,'abcdefghi',false],[2,'abcdefghij',true],[3,'abcdefghijk',true],[4,'  abcdefghi  ',false],[5,'ภาพนับผิด',false],[6,'นับผิดครับ',true],[7,'ภาพนับรถผิด',true]]) test(`TC-G8-${id} reason boundary @E2E`,async({page})=>{const item=await setupOne();await loginUI(page,'reviewer1');await page.goto('/results');const r=await overrideUI(page,item.item,'WARN',reason);expect(r.ok).toBe(ok);if(ok){await expect.poll(async()=> (await rowData(page,item.item)).status).toBe('WARN');expect((await rowData(page,item.item)).originalStatus).toBe('OK');}else{expect((await rowData(page,item.item)).status).toBe('OK');if(id===1){const api=await ov(await as('reviewer1'),item.id,'WARN',reason);expect(api.status).toBe(400);expect(api.body.error).toBe('G8_REASON_SHORT');}}});
  40 | test('TC-G8-8 unauthorized override @E2E',async({page})=>{const item=await setupOne();await loginUI(page,'staff1');await page.goto('/results');await expect(page.getByTestId('override-open')).toHaveCount(0);for(const user of ['staff1','admin1'])expect((await ov(await as(user),item.id,'WARN')).status).toBe(403);await loginUI(page,'admin1');expect((await page.goto('/results')).status()).toBe(403);expect((await (await as('reviewer1')).items())[0].status).toBe('OK');});
  41 | test('TC-G8-9 repeated override keeps original and history @E2E',async({page})=>{const item=await setupOne(),v=await as('reviewer1');expect((await ov(v,item.id,'WARN')).status).toBe(200);await loginUI(page,'reviewer1');await page.goto('/results');expect((await rowData(page,item.item)).status).toBe('WARN');expect((await overrideUI(page,item.item,'ALERT','abcdefghij')).ok).toBe(true);await expect.poll(async()=> (await rowData(page,item.item)).status).toBe('ALERT');expect((await rowData(page,item.item)).originalStatus).toBe('OK');const x=(await v.items())[0];expect(x.override).toMatchObject({old_status:'WARN',new_status:'ALERT',by:'reviewer1'});expect(Number.isNaN(Date.parse(x.override.at))).toBe(false);expect(Number(psql(`SELECT count(*) FROM overrides WHERE item_id=${Number(item.id)}`))).toBe(2);});
  42 | test('TC-G8-10 queued override prohibited @E2E',async({page})=>{await reset();await dispatcher(true);try{await send(await as('staff1'),[file('c5_b0_t0.jpg')]);const v=await as('reviewer1'),item=(await v.items())[0];await loginUI(page,'reviewer1');await page.goto('/results');await expect(page.getByTestId('override-open')).toBeDisabled();const r=await ov(v,item.id,'WARN');expect(r.status).toBe(400);expect(r.body.error).toBe('NOT_FINAL');expect((await rowData(page,item.item)).status).toBe('QUEUED');}finally{await reset();}});
  43 | 
  44 | async function reportPrep(spec,user='staff1',change=false){await reset();const s=await as(user), all=[];for(const [status,count] of Object.entries(spec)){const def={ok:['c5_b0_t0','jpg_640x640.jpg'],warn:['c16_b0_t0','jpg_640x640.jpg'],alert:['c31_b0_t0','jpg_640x640.jpg'],invalid:['c5_b0_t0_invalid','jpg_640x319.jpg'],error:['c5_b0_t0_poison','jpg_640x640.jpg']}[status];for(let i=0;i<count;i++)all.push(file(`${def[0]}_${i}.jpg`,def[1]));}for(let i=0;i<all.length;i+=30)await send(s,all.slice(i,i+30));const rows=await waitFinal(all.length,{timeout:120000});const observed={ok:0,warn:0,alert:0,invalid:0,error:0};for(const r of rows)observed[r.status.toLowerCase()]++;for(const [k,v] of Object.entries(spec))expect(observed[k]).toBe(v);if(change){const item=rows.find(x=>x.status==='OK');expect((await ov(await as('reviewer1'),item.id,'WARN')).status).toBe(200);}return rows;}
  45 | async function report(page,unit='U1'){await loginUI(page,'reviewer1');await page.goto('/report');const row=page.locator(`[data-testid="report-row"][data-unit="${unit}"]`);await expect(row).toBeVisible();return row;}
  46 | async function attrs(row,obj){for(const [k,v] of Object.entries(obj))await expect(row).toHaveAttribute(`data-${k}`,String(v));}
  47 | const repU2={ok:7,warn:3,invalid:2,error:1};
  48 | for(const [id,spec,expected] of [[1,{ok:51,warn:22},{'ok-rate':'69.9',alert:'red',total:'73'}],[3,{ok:47,warn:20},{'ok-rate':'70.1',alert:'none',total:'67'}]]) test(`TC-G10-${id} report threshold @E2E`,async({page})=>{await reportPrep(spec);await attrs(await report(page),expected);});
  49 | test('TC-G10-2 threshold 70 @E2E',async({page})=>{await reportPrep(repU2,'staff2');await attrs(await report(page,'U2'),{'ok-rate':'70.0',alert:'none',total:'13'});});
  50 | test('TC-G9-1 invalid and error excluded @E2E',async({page})=>{await reportPrep(repU2,'staff2');await attrs(await report(page,'U2'),{'n-ok':7,'n-warn':3,'n-alert':0,'n-invalid':2,'n-error':1,'ok-rate':'70.0'});});
  51 | test('TC-G9-2 report after override @E2E',async({page})=>{const items=await reportPrep(repU2,'staff2');const item=items.find(x=>x.status==='OK');await loginUI(page,'reviewer1');await page.goto('/results');expect((await overrideUI(page,item.item,'WARN','abcdefghij')).ok).toBe(true);await attrs(await report(page,'U2'),{'n-ok':6,'n-warn':4,'ok-rate':'60.0',alert:'red',total:13});});
  52 | for(const [id,spec,expected] of [[4,{invalid:2},{'ok-rate':'NA',alert:'none',total:2,'n-invalid':2}],[5,{ok:1,warn:15},{'ok-rate':'6.3',alert:'red'}],[6,{ok:2,alert:1},{'ok-rate':'66.7',alert:'red','n-alert':1}]])test(`TC-G9-${id} report calculation @E2E`,async({page})=>{await reportPrep(spec);await attrs(await report(page),expected);});
  53 | test('TC-G9-8 default Bangkok date and previous day @E2E',async({page})=>{await reportPrep({ok:1});const row=await report(page);const today=new Intl.DateTimeFormat('en-CA',{timeZone:'Asia/Bangkok',year:'numeric',month:'2-digit',day:'2-digit'}).format(new Date());const yesterday=new Date(`${today}T00:00:00Z`);yesterday.setUTCDate(yesterday.getUTCDate()-1);await expect(page.getByTestId('report-date')).toHaveValue(today);await attrs(row,{total:1});await page.getByTestId('report-date').fill(yesterday.toISOString().slice(0,10));await expect(page.getByTestId('report-row')).toHaveCount(2);for(const r of await page.getByTestId('report-row').all())await attrs(r,{total:0,'ok-rate':'NA'});});
  54 | for(const [id,change,nums] of [[1,false,'13,7,3,0,2,1,70.0'],[2,true,'13,6,4,0,2,1,60.0']])test(`TC-G11-${id} CSV report @E2E`,async({page})=>{await reportPrep(repU2,'staff2',change);const row=await report(page,'U2');await attrs(row,{'n-ok':change?6:7,'n-warn':change?4:3,'ok-rate':change?'60.0':'70.0'});const date=await page.getByTestId('report-date').inputValue();const [download]=await Promise.all([page.waitForEvent('download'),page.getByTestId('report-export-csv').click()]);const stream=await download.createReadStream();let csv='';for await(const c of stream)csv+=c.toString();const lines=csv.trim().split(/\r?\n/);expect(lines[0]).toBe('date,unit,total,ok,warn,alert,invalid,error,ok_rate');expect(lines).toHaveLength(3);expect(lines[1].split(',')[1]).toBe('U1');expect(lines[2]).toBe(`${date},U2,${nums}`);const keys=['unit','total','n-ok','n-warn','n-alert','n-invalid','n-error','ok-rate'];for(let i=0;i<2;i++){const cells=lines[i+1].split(',');const ui=page.getByTestId('report-row').nth(i);expect(cells[0]).toBe(date);for(let k=0;k<keys.length;k++)expect(cells[k+1]).toBe(await ui.getAttribute('data-'+keys[k]));}});
  55 | 
```