# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: 09-round5.spec.mjs >> TC-FLT-1 status filter
- Location: hw/test/e2e/tests/09-round5.spec.mjs:17:1

# Error details

```
Error: expect(locator).toBeVisible() failed

Locator: getByTestId('results-filter-status')
Expected: visible
Timeout: 15000ms
Error: element(s) not found

Call log:
  - Expect "toBeVisible" getByTestId('results-filter-status') with timeout 15000ms
  - waiting for getByTestId('results-filter-status')

```

```yaml
- banner:
  - link "RoadCount RoadCount ระบบนับรถจากภาพกล้องจราจร":
    - /url: /
    - img "RoadCount"
    - text: RoadCount ระบบนับรถจากภาพกล้องจราจร
  - navigation:
    - link "ส่งงาน":
      - /url: /submit
    - link "ผล":
      - /url: /results
    - text: staff1 · ผู้ส่งงาน · U1
    - button "ออกจากระบบ"
- main:
  - heading "ผลการนับรถ" [level=1]
  - paragraph: ทั้งหมด 3 รายการ · รายการใหม่อยู่บน · ปรับปรุงทุก 1 วินาที
  - table:
    - rowgroup:
      - row "ไฟล์ หน่วยงาน ด่วน สถานะ สถานะเดิม จำนวนรถ ลำดับหยิบ ครั้งที่ส่ง upstream request id เวลารับ":
        - columnheader "ไฟล์"
        - columnheader "หน่วยงาน"
        - columnheader "ด่วน"
        - columnheader "สถานะ"
        - columnheader "สถานะเดิม"
        - columnheader "จำนวนรถ"
        - columnheader "ลำดับหยิบ"
        - columnheader "ครั้งที่ส่ง"
        - columnheader "upstream"
        - columnheader "request id"
        - columnheader "เวลารับ"
    - rowgroup:
      - row "c31_b0_t0.jpg U1 ปกติ แจ้งเตือน แจ้งเตือน รถยนต์ 31 · รถบัส 0 · รถบรรทุก 0 3 1 127.0.0.1:8101 4f81cf1d18e11e662017b9d69d7fc531 2026-12-21 13:59:06":
        - cell "c31_b0_t0.jpg"
        - cell "U1"
        - cell "ปกติ"
        - cell "แจ้งเตือน"
        - cell "แจ้งเตือน"
        - cell "รถยนต์ 31 · รถบัส 0 · รถบรรทุก 0"
        - cell "3"
        - cell "1"
        - cell "127.0.0.1:8101"
        - cell "4f81cf1d18e11e662017b9d69d7fc531"
        - cell "2026-12-21 13:59:06"
      - row "c16_b0_t0.jpg U1 ปกติ เฝ้าระวัง เฝ้าระวัง รถยนต์ 16 · รถบัส 0 · รถบรรทุก 0 2 1 127.0.0.1:8101 1859cdbb61e2447f20c05a9d8622a867 2026-12-21 13:59:06":
        - cell "c16_b0_t0.jpg"
        - cell "U1"
        - cell "ปกติ"
        - cell "เฝ้าระวัง"
        - cell "เฝ้าระวัง"
        - cell "รถยนต์ 16 · รถบัส 0 · รถบรรทุก 0"
        - cell "2"
        - cell "1"
        - cell "127.0.0.1:8101"
        - cell "1859cdbb61e2447f20c05a9d8622a867"
        - cell "2026-12-21 13:59:06"
      - row "c5_b0_t0.jpg U1 ปกติ ปกติ ปกติ รถยนต์ 5 · รถบัส 0 · รถบรรทุก 0 1 1 127.0.0.1:8201 15e98aabdb629ee54f989b78a83917f6 2026-12-21 13:59:06":
        - cell "c5_b0_t0.jpg"
        - cell "U1"
        - cell "ปกติ"
        - cell "ปกติ"
        - cell "ปกติ"
        - cell "รถยนต์ 5 · รถบัส 0 · รถบรรทุก 0"
        - cell "1"
        - cell "1"
        - cell "127.0.0.1:8201"
        - cell "15e98aabdb629ee54f989b78a83917f6"
        - cell "2026-12-21 13:59:06"
- contentinfo: hw-12a-xxxxxx · mock · unknown · 2026-12-21T06:59:21Z
- alert
```

# Test source

```ts
  1  | import {test,expect,loginUI,rowData,allRows,consolePage} from '../lib/fixture.mjs';
  2  | import {file,files,seqNames,nginxLog,compose,sleep} from '../lib/env.mjs';
  3  | import {reset,as,dispatcher,waitFinal,waitPending,waitHealth} from '../lib/api.mjs';
  4  | const send=async(a,f,u=false)=>expect((await a.submit(f,u)).status).toBe(201);
  5  | const names=(p,n)=>seqNames(`c1_b0_t0_${p}`,1,n);
  6  | const batch=async(a,ns)=>{for(let i=0;i<ns.length;i+=30)await send(a,files(ns.slice(i,i+30)));};
  7  | const setup=async()=>{await reset();return as('staff1');};
  8  | test('TC-RES-1 300 results',async({page})=>{const a=await setup();for(let i=1;i<=10;i++)await batch(a,names(`b${i}_`,30));await waitFinal(300,{timeout:120000});await loginUI(page,'staff1');await page.goto('/results');const r=await allRows(page);expect(r).toHaveLength(300);expect(r[0].item).toContain('_b10_');expect(r.at(-1).item).toContain('_b1_');expect(await page.getByRole('button',{name:/next|previous|ถัดไป|ก่อนหน้า/i}).count()).toBe(0);});
  9  | test('TC-RES-2 auto refresh',async({page})=>{const a=await setup();await loginUI(page,'staff1');await page.goto('/results');await page.evaluate(()=>window.__marker=1);await send(a,[file('c16_b0_t0.jpg')]);await expect(page.locator('[data-testid="result-row"][data-item="c16_b0_t0.jpg"]')).toHaveAttribute('data-status','WARN',{timeout:5000});expect(await page.evaluate(()=>window.__marker)).toBe(1);});
  10 | test('TC-RES-3 attributes',async({page})=>{const a=await setup();await dispatcher(true);try{await send(a,[file('c12_b1_t3_a.jpg')]);await loginUI(page,'staff1');await page.goto('/results');const d=await rowData(page,'c12_b1_t3_a.jpg');for(const k of ['item','unit','urgent','status','originalStatus','seq','attempts','upstream','requestId'])expect(d).toHaveProperty(k);expect(d).toMatchObject({item:'c12_b1_t3_a.jpg',seq:'',attempts:'0',originalStatus:''});}finally{await reset();await dispatcher(false);}});
  11 | test('TC-TAPI-2 reset and seq',async({page})=>{const a=await setup();await send(a,files(names('reset',3)));await waitFinal(3);await reset();expect(await a.items()).toHaveLength(0);await send(a,[file('c1_b0_t0_after.jpg')]);await waitFinal(1);await loginUI(page,'staff1');await page.goto('/results');expect((await rowData(page,'c1_b0_t0_after.jpg')).seq).toBe('1');});
  12 | test('TC-OUT-1 restart',async({page})=>{const c=await consolePage(page,'TC-OUT-1 restart web');const a=await setup();await dispatcher(true);try{await send(a,files(names('out',5)));compose('restart','web');await waitHealth();const b=await as('staff1');let r=await b.items();await c.log(`after restart ${r.map(x=>x.status).join(',')}`);expect(r).toHaveLength(5);expect(r.every(x=>x.status==='QUEUED')).toBe(true);await dispatcher(false);r=await waitFinal(5);await c.log(`final ${r.map(x=>x.status+':'+x.attempts).join(',')}`);expect(r.every(x=>x.attempts<=3)).toBe(true);}finally{await dispatcher(false);}});
  13 | test('TC-NGX-1 request IDs',async({page})=>{const c=await consolePage(page,'TC-NGX-1 access log');const a=await setup(),start=nginxLog().length;await batch(a,names('ngx',10));const r=await waitFinal(10),lines=nginxLog().slice(start).trim().split('\n');for(const x of r){const found=lines.filter(l=>l.startsWith(x.request_id+'|'));await c.log(`${x.item}: ${found.length} entries`);expect(found).toHaveLength(1);const f=found[0].split('|');expect(f).toHaveLength(9);expect(f[2]).toMatch(/^127\.0\.0\.1:8[12]01$/);expect(f[8]).toMatch(/^hw-12a-/);}});
  14 | test('TC-LB-1 distribution',async({page})=>{const a=await setup(),start=nginxLog().length;await batch(a,names('lb',30));await waitFinal(30);await loginUI(page,'admin1');await page.goto('/telemetry');const r=page.getByTestId('upstream-row');await expect(r).toHaveCount(2);let n=0;for(const x of await r.all()){expect(await x.getAttribute('data-state')).toBe('up');const v=Number(await x.getAttribute('data-count'));expect(v).toBeGreaterThan(0);n+=v;}expect(n).toBe(30);const l=nginxLog().slice(start);expect(l).toContain('127.0.0.1:8101');expect(l).toContain('127.0.0.1:8201');});
  15 | test('TC-FO-1 failover',async({page})=>{const c=await consolePage(page,'TC-FO-1 stop mock-ai-1');const a=await setup();try{compose('stop','mock-ai-1');await sleep(10000);await batch(a,names('fo',20));const r=await waitFinal(20,{timeout:60000});await c.log(`OK ${r.filter(x=>x.status==='OK').length}/20`);expect(r.every(x=>x.status==='OK')).toBe(true);await loginUI(page,'admin1');await page.goto('/telemetry');await expect(page.locator('[data-testid="upstream-row"][data-upstream="127.0.0.1:8201"]')).toHaveAttribute('data-state','down');}finally{compose('start','mock-ai-1');await sleep(12000);}});
  16 | test('TC-TEL-1 pending',async({page})=>{const a=await setup();await dispatcher(true);try{await batch(a,names('normal',12));await send(a,files(names('urgent',3)),true);await loginUI(page,'admin1');await page.goto('/telemetry');await expect(page.getByTestId('telemetry-pending')).toHaveText('12');await dispatcher(false);await waitPending(0);await expect(page.getByTestId('telemetry-pending')).toHaveText('0');}finally{await reset();await dispatcher(false);}});
> 17 | test('TC-FLT-1 status filter',async({page})=>{const a=await setup();await send(a,files(['c5_b0_t0.jpg','c16_b0_t0.jpg','c31_b0_t0.jpg']));await waitFinal(3);await loginUI(page,'staff1');await page.goto('/results');await expect(page.getByTestId('result-row')).toHaveCount(3);const f=page.getByTestId('results-filter-status');await expect(f).toBeVisible();await f.selectOption('ALERT');await expect(page.getByTestId('result-row')).toHaveCount(1);await expect(page.getByTestId('result-row')).toHaveAttribute('data-status','ALERT');await f.selectOption('');await expect(page.getByTestId('result-row')).toHaveCount(3);});
     |                                                                                                                                                                                                                                                                                                                                                     ^ Error: expect(locator).toBeVisible() failed
  18 | test('TC-BLD-1 build stamp',async({page})=>{await reset();for(const [user,url] of [[null,'/login'],['staff1','/submit'],['staff1','/results'],['reviewer1','/report'],['admin1','/telemetry'],['staff1','/telemetry']]){if(user)await loginUI(page,user);else await page.context().clearCookies();await page.goto(url);const s=page.getByTestId('build-stamp');await expect(s).toBeVisible();const t=await s.innerText();expect(t).toMatch(/hw-12a-\S+\s*·\s*mock\s*·\s*[0-9a-f]{7}\s*·\s*\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ/);expect(Math.abs(Date.now()-Date.parse(t.match(/\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ/)[0]))).toBeLessThanOrEqual(5000);}});
  19 | test('TC-SEC-1 authorization',async({page})=>{const c=await consolePage(page,'TC-SEC-1 NGINX authorization');const code=`(async()=>{for(const mode of ['none','bad','good']){let h={};if(mode==='bad')h.Authorization='Bearer incorrect';if(mode==='good')h.Authorization='Bearer '+process.env.AI_API_KEY;let f=new FormData();f.append('file',new Blob([Buffer.from([255,216,255,217])],{type:'image/jpeg'}),'c1_b0_t0.jpg');let r=await fetch(process.env.AI_BASE_URL+'/predict',{method:'POST',headers:h,body:f});console.log(JSON.stringify({mode,status:r.status,id:!!r.headers.get('x-request-id'),up:!!r.headers.get('x-upstream')}));}})()`;const r=compose('exec','-T','web','node','-e',code).trim().split('\n').map(JSON.parse);for(const x of r)await c.log(JSON.stringify(x));expect(r.map(x=>x.status)).toEqual([401,401,200]);expect(r[2].id&&r[2].up).toBe(true);});
  20 | 
```