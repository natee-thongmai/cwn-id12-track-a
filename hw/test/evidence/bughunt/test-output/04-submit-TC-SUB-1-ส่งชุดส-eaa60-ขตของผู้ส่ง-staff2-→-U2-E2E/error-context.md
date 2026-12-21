# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: 04-submit.spec.mjs >> TC-SUB-1 ส่งชุดสำเร็จและผูกเขตของผู้ส่ง (staff2 → U2) @E2E
- Location: hw/test/e2e/tests/04-submit.spec.mjs:47:1

# Error details

```
Error: expect(received).toBe(expected) // Object.is equality

Expected: "WARN"
Received: "OK"
```

# Page snapshot

```yaml
- generic [active] [ref=f2e1]:
  - generic [ref=f2e3]:
    - banner [ref=f2e4]:
      - link "RoadCount RoadCount ระบบนับรถจากภาพกล้องจราจร" [ref=f2e5] [cursor=pointer]:
        - /url: /
        - img "RoadCount" [ref=f2e6]
        - generic [ref=f2e7]:
          - text: RoadCount
          - generic [ref=f2e8]: ระบบนับรถจากภาพกล้องจราจร
      - navigation [ref=f2e9]:
        - link "ส่งงาน" [ref=f2e10] [cursor=pointer]:
          - /url: /submit
        - link "ผล" [ref=f2e11] [cursor=pointer]:
          - /url: /results
        - generic [ref=f2e12]: staff2 · ผู้ส่งงาน · U2
        - button "ออกจากระบบ" [ref=f2e13] [cursor=pointer]
    - main [ref=f2e14]:
      - heading "ผลการนับรถ" [level=1] [ref=f2e15]
      - paragraph [ref=f2e16]: ทั้งหมด 2 รายการ · รายการใหม่อยู่บน · ปรับปรุงทุก 1 วินาที
      - table [ref=f2e18]:
        - rowgroup [ref=f2e19]:
          - row [ref=f2e20]:
            - columnheader "ไฟล์" [ref=f2e21]
            - columnheader "หน่วยงาน" [ref=f2e22]
            - columnheader "ด่วน" [ref=f2e23]
            - columnheader "สถานะ" [ref=f2e24]
            - columnheader "สถานะเดิม" [ref=f2e25]
            - columnheader "จำนวนรถ" [ref=f2e26]
            - columnheader "ลำดับหยิบ" [ref=f2e27]
            - columnheader "ครั้งที่ส่ง" [ref=f2e28]
            - columnheader "upstream" [ref=f2e29]
            - columnheader "request id" [ref=f2e30]
            - columnheader "เวลารับ" [ref=f2e31]
        - rowgroup [ref=f2e32]:
          - row [ref=f2e33]:
            - cell "c16_b0_t0_02.jpg" [ref=f2e34]
            - cell "U2" [ref=f2e35]
            - cell "ปกติ" [ref=f2e36]
            - cell "ปกติ" [ref=f2e37]
            - cell "ปกติ" [ref=f2e39]
            - cell "รถยนต์ 16 · รถบัส 0 · รถบรรทุก 0" [ref=f2e40]
            - cell "2" [ref=f2e41]
            - cell "1" [ref=f2e42]
            - cell "127.0.0.1:8101" [ref=f2e43]
            - cell "c25b0f58c67783f7dad80b94119dd2df" [ref=f2e44]
            - cell "2026-12-21 13:21:42" [ref=f2e45]
          - row [ref=f2e46]:
            - cell "c1_b0_t0_01.jpg" [ref=f2e47]
            - cell "U2" [ref=f2e48]
            - cell "ปกติ" [ref=f2e49]
            - cell "ปกติ" [ref=f2e50]
            - cell "ปกติ" [ref=f2e52]
            - cell "รถยนต์ 1 · รถบัส 0 · รถบรรทุก 0" [ref=f2e53]
            - cell "1" [ref=f2e54]
            - cell "1" [ref=f2e55]
            - cell "127.0.0.1:8101" [ref=f2e56]
            - cell "127df4c08a8b6db37c661ebf44ef3907" [ref=f2e57]
            - cell "2026-12-21 13:21:42" [ref=f2e58]
    - contentinfo [ref=f2e59]: hw-12a-xxxxxx · mock · 41330d5 · 2026-12-21T06:21:42Z
  - alert [ref=f2e60]
```

# Test source

```ts
  1   | // TEST-PLAN 4.3 (G1 · G2 · G3 · batch intake) and TC-G4-3 · single-TC run units.
  2   | import { test, expect, loginUI, submitUI, waitRowsFinal, allRows, rowData, pageApi } from '../lib/fixture.mjs';
  3   | import { file, files, seqNames, sleep } from '../lib/env.mjs';
  4   | import { reset, as, dispatcher, waitFinal } from '../lib/api.mjs';
  5   | 
  6   | const THAI = /[฀-๿]/;
  7   | 
  8   | // "ปฏิเสธทั้งชุด": submit-error in Thai, same number of rows before/after, API error code.
  9   | async function rejected(page, list, code, { urgent = false, http = 400 } = {}) {
  10  |   await reset();
  11  |   await loginUI(page, 'staff1');
  12  |   const before = (await (await as('reviewer1')).items()).length;
  13  |   const r = await submitUI(page, list, { urgent });
  14  |   expect(r.ok, JSON.stringify(r)).toBe(false);
  15  |   expect(r.text).toMatch(THAI);
  16  |   const api = await (await as('staff1')).submit(list, urgent);
  17  |   expect(api.status).toBe(http);
  18  |   expect(api.body.error).toBe(code);
  19  |   await page.goto('/results');
  20  |   await sleep(1200);
  21  |   const after = (await (await as('reviewer1')).items()).length;
  22  |   expect(after).toBe(before);
  23  |   expect(await page.locator('[data-testid="result-row"]').count()).toBe(0);
  24  |   return { ui: r, api };
  25  | }
  26  | 
  27  | async function accepted(page, list, { urgent = false, user = 'staff1', expectStatus = null, timeout = 60000 } = {}) {
  28  |   await reset();
  29  |   await loginUI(page, user);
  30  |   const t0 = Date.now();
  31  |   const r = await submitUI(page, list, { urgent });
  32  |   expect(r.ok, JSON.stringify(r)).toBe(true);
  33  |   expect(r.http).toBe(201);
  34  |   expect(r.body.accepted).toBe(list.length);
  35  |   const names = list.map(f => f.name);
  36  |   await waitRowsFinal(page, names, timeout);
  37  |   const elapsed = Date.now() - t0;
  38  |   const rows = await allRows(page);
  39  |   expect(rows.length).toBe(list.length);
  40  |   for (const d of rows) {
  41  |     expect(d.urgent).toBe(String(urgent));
  42  |     if (expectStatus) expect(d.status, d.item).toBe(expectStatus);
  43  |   }
  44  |   return { r, rows, elapsed };
  45  | }
  46  | 
  47  | test('TC-SUB-1 ส่งชุดสำเร็จและผูกเขตของผู้ส่ง (staff2 → U2) @E2E', async ({ page }) => {
  48  |   const { r, rows } = await accepted(page, [file('c1_b0_t0_01.jpg'), file('c16_b0_t0_02.jpg')], { user: 'staff2' });
  49  |   expect(r.body.items.every(x => x.status === 'QUEUED')).toBe(true);
  50  |   expect(r.text).toMatch(THAI);
  51  |   expect(await page.getByTestId('submit-error').count()).toBe(0);
  52  |   expect(rows.every(d => d.unit === 'U2')).toBe(true);
  53  |   expect(rows.find(d => d.item === 'c1_b0_t0_01.jpg').status).toBe('OK');
> 54  |   expect(rows.find(d => d.item === 'c16_b0_t0_02.jpg').status).toBe('WARN');
      |                                                                ^ Error: expect(received).toBe(expected) // Object.is equality
  55  | });
  56  | 
  57  | test('TC-G1-1 ชุดว่าง → ปฏิเสธ G1_EMPTY @E2E', async ({ page }) => {
  58  |   await rejected(page, [], 'G1_EMPTY');
  59  | });
  60  | test('TC-G1-2 1 ภาพ (เส้นล่าง เท่ากับ) → รับ OK @E2E', async ({ page }) => {
  61  |   await accepted(page, [file('c1_b0_t0_01.jpg')], { expectStatus: 'OK' });
  62  | });
  63  | test('TC-G1-3 29 ภาพ → รับ 29 แถว @E2E', async ({ page }) => {
  64  |   await accepted(page, files(seqNames('c1_b0_t0_', 1, 29)), { expectStatus: 'OK' });
  65  | });
  66  | test('TC-G1-4 30 ภาพ → รับ 30 แถว · OK ครบภายใน 60 วินาที @E2E', async ({ page }) => {
  67  |   const { elapsed } = await accepted(page, files(seqNames('c1_b0_t0_', 1, 30)), { expectStatus: 'OK', timeout: 60000 });
  68  |   test.info().annotations.push({ type: 'elapsed_ms', description: String(elapsed) });
  69  |   expect(elapsed).toBeLessThanOrEqual(60000);
  70  | });
  71  | test('TC-G1-5 31 ภาพ → ปฏิเสธ G1_TOO_MANY @E2E', async ({ page }) => {
  72  |   await rejected(page, files(seqNames('c1_b0_t0_', 1, 31)), 'G1_TOO_MANY');
  73  | });
  74  | 
  75  | test('TC-G2-1 ขนาด 5 MB − 1 ไบต์ (5,242,879) → รับ OK @E2E', async ({ page }) => {
  76  |   await accepted(page, [file('c3_b0_t0_size.jpg', 'jpg_size_lt.jpg')], { expectStatus: 'OK' });
  77  | });
  78  | test('TC-G2-2 ขนาด 5 MB พอดี (5,242,880) → รับ OK @E2E', async ({ page }) => {
  79  |   await accepted(page, [file('c3_b0_t0_size.jpg', 'jpg_size_eq.jpg')], { expectStatus: 'OK' });
  80  | });
  81  | test('TC-G2-3 ขนาด 5 MB + 1 ไบต์ ในชุดที่มีไฟล์ดี → ปฏิเสธ G2_SIZE @E2E', async ({ page }) => {
  82  |   await rejected(page, [file('c3_b0_t0_size.jpg', 'jpg_size_gt.jpg'), file('c1_b0_t0.jpg')], 'G2_SIZE');
  83  | });
  84  | test('TC-G2-4 ไฟล์ผิดชนิด (GIF จริง) → ปฏิเสธ G2_TYPE @E2E', async ({ page }) => {
  85  |   await rejected(page, [file('c1_b0_t0.jpg'), file('anim.gif', 'anim.gif')], 'G2_TYPE');
  86  | });
  87  | test('TC-G2-5 ไฟล์ข้อความ → ปฏิเสธ G2_TYPE @E2E', async ({ page }) => {
  88  |   await rejected(page, [file('c1_b0_t0.jpg'), file('notes.txt', 'notes.txt')], 'G2_TYPE');
  89  | });
  90  | test('TC-G2-6 นามสกุล .jpg แต่เนื้อไม่ใช่ภาพ → ปฏิเสธ G2_TYPE @E2E', async ({ page }) => {
  91  |   await rejected(page, [file('fake.jpg', 'fake.jpg')], 'G2_TYPE');
  92  | });
  93  | test('TC-G2-7 PNG จริงถูกรับ → OK @E2E', async ({ page }) => {
  94  |   await accepted(page, [file('c1_b0_t0.png', 'png_640x640.png')], { expectStatus: 'OK' });
  95  | });
  96  | 
  97  | const U = n => seqNames('c1_b0_t0_u', 1, n);
  98  | test('TC-G3-1 ชุดด่วน 4 ภาพ → รับ 4 แถว ด่วน @E2E', async ({ page }) => {
  99  |   await accepted(page, files(U(4)), { urgent: true });
  100 | });
  101 | test('TC-G3-2 ชุดด่วน 5 ภาพ (เท่ากับเส้น) → รับ 5 แถว ด่วน @E2E', async ({ page }) => {
  102 |   await accepted(page, files(U(5)), { urgent: true });
  103 | });
  104 | test('TC-G3-3 ชุดด่วน 6 ภาพ → ปฏิเสธ G3_URGENT_LIMIT @E2E', async ({ page }) => {
  105 |   await rejected(page, files(U(6)), 'G3_URGENT_LIMIT', { urgent: true });
  106 | });
  107 | test('TC-G3-4 6 ภาพแบบปกติถูกรับ @E2E', async ({ page }) => {
  108 |   await accepted(page, files(U(6)), { urgent: false });
  109 | });
  110 | 
  111 | test('TC-G4-3 ไม่มีปกติรอ → ด่วนติดกัน 10 รายการ เรียง U1…U10 @E2E', async ({ page }) => {
  112 |   await reset();
  113 |   await dispatcher(true);
  114 |   const s1 = await (await as('staff1')).submit(files(seqNames('c1_b0_t0_u', 1, 5)), true);
  115 |   const s2 = await (await as('staff2')).submit(files(seqNames('c1_b0_t0_u', 6, 10)), true);
  116 |   expect([s1.status, s2.status]).toEqual([201, 201]);
  117 |   await loginUI(page, 'reviewer1');
  118 |   await page.goto('/results');
  119 |   await sleep(1500); // queued rows visible before the dispatcher resumes
  120 |   await dispatcher(false);
  121 |   const names = seqNames('c1_b0_t0_u', 1, 10);
  122 |   await waitRowsFinal(page, names);
  123 |   const rows = await allRows(page);
  124 |   const bySeq = rows.slice().sort((a, b) => Number(a.seq) - Number(b.seq));
  125 |   expect(bySeq.map(r => r.seq)).toEqual(Array.from({ length: 10 }, (_, i) => String(i + 1)));
  126 |   expect(bySeq.every(r => r.urgent === 'true')).toBe(true);
  127 |   expect(bySeq.map(r => r.item)).toEqual(names);
  128 | });
  129 | 
```