# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: 07-isolation.spec.mjs >> TC-G12-4 admin cannot override @API
- Location: hw/test/e2e/tests/07-isolation.spec.mjs:20:1

# Error details

```
Error: expect(received).toBe(expected) // Object.is equality

Expected: "OK"
Received: "ERROR"
```

# Test source

```ts
  1  | import { test, expect, loginUI } from '../lib/fixture.mjs';
  2  | import { file } from '../lib/env.mjs';
  3  | import { Api, reset, as, waitFinal } from '../lib/api.mjs';
  4  | 
  5  | test.beforeAll(async () => {
  6  |  await reset(); const s1=await as('staff1'), s2=await as('staff2');
  7  |  expect((await s1.submit([file('c1_b0_t0_s1.jpg')])).status).toBe(201);
  8  |  expect((await s2.submit([file('c1_b0_t0_s2.jpg')])).status).toBe(201);
  9  |  await waitFinal(2);
  10 | });
  11 | test('TC-G12-1 staff sees only own unit @E2E', async ({page})=>{
  12 |  await loginUI(page,'staff2'); await page.goto('/results'); const rows=page.getByTestId('result-row'); await expect(rows).toHaveCount(1);
  13 |  await expect(rows.first()).toHaveAttribute('data-unit','U2'); await expect(rows.first()).toHaveAttribute('data-item','c1_b0_t0_s2.jpg');
  14 |  const r=await page.request.get('/api/items'); const v=await r.json(); expect(v.items.length).toBe(1); expect(v.items.every(x=>x.unit==='U2' && x.item!=='c1_b0_t0_s1.jpg')).toBe(true);
  15 | });
  16 | test('TC-G12-2 reviewer sees both units @E2E', async ({page})=>{
  17 |  await loginUI(page,'reviewer1'); await page.goto('/results'); const rows=page.getByTestId('result-row'); await expect(rows).toHaveCount(2);
  18 |  expect((await rows.evaluateAll(els=>els.map(e=>e.dataset.unit))).sort()).toEqual(['U1','U2']); await expect(page.getByTestId('override-open')).toHaveCount(2);
  19 | });
  20 | test('TC-G12-4 admin cannot override @API', async ({page})=>{
  21 |  await reset(); const staff=await as('staff1'), admin=await as('admin1'); expect((await staff.submit([file('c5_b0_t0.jpg')])).status).toBe(201);
> 22 |  const items=await waitFinal(1); expect(items[0].status).toBe('OK'); const r=await admin.req('POST',`/api/items/${items[0].id}/override`,{json:{status:'WARN',reason:'abcdefghij'}}); expect(r.status).toBe(403);
     |                                                          ^ Error: expect(received).toBe(expected) // Object.is equality
  23 |  expect((await (await as('reviewer1')).items())[0].status).toBe('OK'); await page.setContent(`<p>TC-G12-4: HTTP ${r.status}; status OK</p>`);
  24 | });
  25 | test('TC-G9-3 empty report @E2E', async ({page})=>{
  26 |  await reset(); await loginUI(page,'reviewer1'); await page.goto('/report'); const rows=page.getByTestId('report-row'); await expect(rows).toHaveCount(2);
  27 |  for (let i=0;i<2;i++){const row=rows.nth(i);await expect(row).toHaveAttribute('data-unit',i?'U2':'U1');await expect(row).toHaveAttribute('data-ok-rate','NA');await expect(row).toHaveAttribute('data-alert','none');await expect(row).toHaveAttribute('data-total','0');}
  28 | });
  29 | 
```