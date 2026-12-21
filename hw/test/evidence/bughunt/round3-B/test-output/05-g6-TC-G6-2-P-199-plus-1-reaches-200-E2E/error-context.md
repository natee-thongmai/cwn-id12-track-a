# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: 05-g6.spec.mjs >> TC-G6-2 P 199 plus 1 reaches 200 @E2E
- Location: hw/test/e2e/tests/05-g6.spec.mjs:8:1

# Error details

```
Error: expect(received).toBe(expected) // Object.is equality

Expected: 201
Received: 429
```

# Page snapshot

```yaml
- generic [active] [ref=e1]:
  - heading "TC-G6-2 · queue 199 → submit 1 → pending 200" [level=1] [ref=e2]
  - generic [ref=e3]:
    - generic [ref=e4]: P = 199; submit one normal image
    - generic [ref=e5]: HTTP 429; expected 201
```

# Test source

```ts
  1  | // Standalone preparation is permitted by TEST-PLAN section 2.2.
  2  | // Added after the blind BUG-HUNT and after consulting BUGS-SECRET; its results
  3  | // are reported separately from blind discovery.
  4  | import { test, expect, consolePage } from '../lib/fixture.mjs';
  5  | import { file, files, seqNames } from '../lib/env.mjs';
  6  | import { reset, as, dispatcher } from '../lib/api.mjs';
  7  | 
  8  | test('TC-G6-2 P 199 plus 1 reaches 200 @E2E', async ({ page }) => {
  9  |   const c = await consolePage(page, 'TC-G6-2 · queue 199 → submit 1 → pending 200');
  10 |   await reset();
  11 |   await dispatcher(true);
  12 |   const staff = await as('staff1');
  13 |   const admin = await as('admin1');
  14 |   try {
  15 |     for (let i = 0; i < 6; i++) {
  16 |       const r = await staff.submit(files(seqNames(`c1_b0_t0_${i}_`, 1, 30)));
  17 |       expect(r.status).toBe(201);
  18 |     }
  19 |     const prep = await staff.submit(files(seqNames('c1_b0_t0_pre_', 1, 19)));
  20 |     expect(prep.status).toBe(201);
  21 |     expect((await admin.telemetry()).pending).toBe(199);
  22 |     await c.log('P = 199; submit one normal image', 'cmd');
  23 |     const r = await staff.submit([file('c1_b0_t0_boundary.jpg')]);
  24 |     await c.log(`HTTP ${r.status}; expected 201`);
> 25 |     expect(r.status).toBe(201);
     |                      ^ Error: expect(received).toBe(expected) // Object.is equality
  26 |     const pending = (await admin.telemetry()).pending;
  27 |     await c.check('P = 200', pending === 200, String(pending));
  28 |     expect(pending).toBe(200);
  29 |   } finally {
  30 |     await reset();
  31 |     await dispatcher(false);
  32 |   }
  33 | });
  34 | 
```