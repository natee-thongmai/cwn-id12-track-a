// Standalone preparation is permitted by TEST-PLAN section 2.2.
// Added after the blind BUG-HUNT and after consulting BUGS-SECRET; its results
// are reported separately from blind discovery.
import { test, expect, consolePage } from '../lib/fixture.mjs';
import { file, files, seqNames } from '../lib/env.mjs';
import { reset, as, dispatcher } from '../lib/api.mjs';

test('TC-G6-2 P 199 plus 1 reaches 200 @E2E', async ({ page }) => {
  const c = await consolePage(page, 'TC-G6-2 · queue 199 → submit 1 → pending 200');
  await reset();
  await dispatcher(true);
  const staff = await as('staff1');
  const admin = await as('admin1');
  try {
    for (let i = 0; i < 6; i++) {
      const r = await staff.submit(files(seqNames(`c1_b0_t0_${i}_`, 1, 30)));
      expect(r.status).toBe(201);
    }
    const prep = await staff.submit(files(seqNames('c1_b0_t0_pre_', 1, 19)));
    expect(prep.status).toBe(201);
    expect((await admin.telemetry()).pending).toBe(199);
    await c.log('P = 199; submit one normal image', 'cmd');
    const r = await staff.submit([file('c1_b0_t0_boundary.jpg')]);
    await c.log(`HTTP ${r.status}; expected 201`);
    expect(r.status).toBe(201);
    const pending = (await admin.telemetry()).pending;
    await c.check('P = 200', pending === 200, String(pending));
    expect(pending).toBe(200);
  } finally {
    await reset();
    await dispatcher(false);
  }
});
