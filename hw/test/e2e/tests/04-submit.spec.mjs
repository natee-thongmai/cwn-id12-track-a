// TEST-PLAN 4.3 (G1 · G2 · G3 · batch intake) and TC-G4-3 · single-TC run units.
import { test, expect, loginUI, submitUI, waitRowsFinal, allRows, rowData, pageApi } from '../lib/fixture.mjs';
import { file, files, seqNames, sleep } from '../lib/env.mjs';
import { reset, as, dispatcher, waitFinal } from '../lib/api.mjs';

const THAI = /[฀-๿]/;

// "ปฏิเสธทั้งชุด": submit-error in Thai, same number of rows before/after, API error code.
async function rejected(page, list, code, { urgent = false, http = 400 } = {}) {
  await reset();
  await loginUI(page, 'staff1');
  const before = (await (await as('reviewer1')).items()).length;
  const r = await submitUI(page, list, { urgent });
  expect(r.ok, JSON.stringify(r)).toBe(false);
  expect(r.text).toMatch(THAI);
  const api = await (await as('staff1')).submit(list, urgent);
  expect(api.status).toBe(http);
  expect(api.body.error).toBe(code);
  await page.goto('/results');
  await sleep(1200);
  const after = (await (await as('reviewer1')).items()).length;
  expect(after).toBe(before);
  expect(await page.locator('[data-testid="result-row"]').count()).toBe(0);
  return { ui: r, api };
}

async function accepted(page, list, { urgent = false, user = 'staff1', expectStatus = null, timeout = 60000 } = {}) {
  await reset();
  await loginUI(page, user);
  const t0 = Date.now();
  const r = await submitUI(page, list, { urgent });
  expect(r.ok, JSON.stringify(r)).toBe(true);
  expect(r.http).toBe(201);
  expect(r.body.accepted).toBe(list.length);
  const names = list.map(f => f.name);
  await waitRowsFinal(page, names, timeout);
  const elapsed = Date.now() - t0;
  const rows = await allRows(page);
  expect(rows.length).toBe(list.length);
  for (const d of rows) {
    expect(d.urgent).toBe(String(urgent));
    if (expectStatus) expect(d.status, d.item).toBe(expectStatus);
  }
  return { r, rows, elapsed };
}

test('TC-SUB-1 ส่งชุดสำเร็จและผูกเขตของผู้ส่ง (staff2 → U2) @E2E', async ({ page }) => {
  const { r, rows } = await accepted(page, [file('c1_b0_t0_01.jpg'), file('c16_b0_t0_02.jpg')], { user: 'staff2' });
  expect(r.body.items.every(x => x.status === 'QUEUED')).toBe(true);
  expect(r.text).toMatch(THAI);
  expect(await page.getByTestId('submit-error').count()).toBe(0);
  expect(rows.every(d => d.unit === 'U2')).toBe(true);
  expect(rows.find(d => d.item === 'c1_b0_t0_01.jpg').status).toBe('OK');
  expect(rows.find(d => d.item === 'c16_b0_t0_02.jpg').status).toBe('WARN');
});

test('TC-G1-1 ชุดว่าง → ปฏิเสธ G1_EMPTY @E2E', async ({ page }) => {
  await rejected(page, [], 'G1_EMPTY');
});
test('TC-G1-2 1 ภาพ (เส้นล่าง เท่ากับ) → รับ OK @E2E', async ({ page }) => {
  await accepted(page, [file('c1_b0_t0_01.jpg')], { expectStatus: 'OK' });
});
test('TC-G1-3 29 ภาพ → รับ 29 แถว @E2E', async ({ page }) => {
  await accepted(page, files(seqNames('c1_b0_t0_', 1, 29)), { expectStatus: 'OK' });
});
test('TC-G1-4 30 ภาพ → รับ 30 แถว · OK ครบภายใน 60 วินาที @E2E', async ({ page }) => {
  const { elapsed } = await accepted(page, files(seqNames('c1_b0_t0_', 1, 30)), { expectStatus: 'OK', timeout: 60000 });
  test.info().annotations.push({ type: 'elapsed_ms', description: String(elapsed) });
  expect(elapsed).toBeLessThanOrEqual(60000);
});
test('TC-G1-5 31 ภาพ → ปฏิเสธ G1_TOO_MANY @E2E', async ({ page }) => {
  await rejected(page, files(seqNames('c1_b0_t0_', 1, 31)), 'G1_TOO_MANY');
});

test('TC-G2-1 ขนาด 5 MB − 1 ไบต์ (5,242,879) → รับ OK @E2E', async ({ page }) => {
  await accepted(page, [file('c3_b0_t0_size.jpg', 'jpg_size_lt.jpg')], { expectStatus: 'OK' });
});
test('TC-G2-2 ขนาด 5 MB พอดี (5,242,880) → รับ OK @E2E', async ({ page }) => {
  await accepted(page, [file('c3_b0_t0_size.jpg', 'jpg_size_eq.jpg')], { expectStatus: 'OK' });
});
test('TC-G2-3 ขนาด 5 MB + 1 ไบต์ ในชุดที่มีไฟล์ดี → ปฏิเสธ G2_SIZE @E2E', async ({ page }) => {
  await rejected(page, [file('c3_b0_t0_size.jpg', 'jpg_size_gt.jpg'), file('c1_b0_t0.jpg')], 'G2_SIZE');
});
test('TC-G2-4 ไฟล์ผิดชนิด (GIF จริง) → ปฏิเสธ G2_TYPE @E2E', async ({ page }) => {
  await rejected(page, [file('c1_b0_t0.jpg'), file('anim.gif', 'anim.gif')], 'G2_TYPE');
});
test('TC-G2-5 ไฟล์ข้อความ → ปฏิเสธ G2_TYPE @E2E', async ({ page }) => {
  await rejected(page, [file('c1_b0_t0.jpg'), file('notes.txt', 'notes.txt')], 'G2_TYPE');
});
test('TC-G2-6 นามสกุล .jpg แต่เนื้อไม่ใช่ภาพ → ปฏิเสธ G2_TYPE @E2E', async ({ page }) => {
  await rejected(page, [file('fake.jpg', 'fake.jpg')], 'G2_TYPE');
});
test('TC-G2-7 PNG จริงถูกรับ → OK @E2E', async ({ page }) => {
  await accepted(page, [file('c1_b0_t0.png', 'png_640x640.png')], { expectStatus: 'OK' });
});

const U = n => seqNames('c1_b0_t0_u', 1, n);
test('TC-G3-1 ชุดด่วน 4 ภาพ → รับ 4 แถว ด่วน @E2E', async ({ page }) => {
  await accepted(page, files(U(4)), { urgent: true });
});
test('TC-G3-2 ชุดด่วน 5 ภาพ (เท่ากับเส้น) → รับ 5 แถว ด่วน @E2E', async ({ page }) => {
  await accepted(page, files(U(5)), { urgent: true });
});
test('TC-G3-3 ชุดด่วน 6 ภาพ → ปฏิเสธ G3_URGENT_LIMIT @E2E', async ({ page }) => {
  await rejected(page, files(U(6)), 'G3_URGENT_LIMIT', { urgent: true });
});
test('TC-G3-4 6 ภาพแบบปกติถูกรับ @E2E', async ({ page }) => {
  await accepted(page, files(U(6)), { urgent: false });
});

test('TC-G4-3 ไม่มีปกติรอ → ด่วนติดกัน 10 รายการ เรียง U1…U10 @E2E', async ({ page }) => {
  await reset();
  await dispatcher(true);
  const s1 = await (await as('staff1')).submit(files(seqNames('c1_b0_t0_u', 1, 5)), true);
  const s2 = await (await as('staff2')).submit(files(seqNames('c1_b0_t0_u', 6, 10)), true);
  expect([s1.status, s2.status]).toEqual([201, 201]);
  await loginUI(page, 'reviewer1');
  await page.goto('/results');
  await sleep(1500); // queued rows visible before the dispatcher resumes
  await dispatcher(false);
  const names = seqNames('c1_b0_t0_u', 1, 10);
  await waitRowsFinal(page, names);
  const rows = await allRows(page);
  const bySeq = rows.slice().sort((a, b) => Number(a.seq) - Number(b.seq));
  expect(bySeq.map(r => r.seq)).toEqual(Array.from({ length: 10 }, (_, i) => String(i + 1)));
  expect(bySeq.every(r => r.urgent === 'true')).toBe(true);
  expect(bySeq.map(r => r.item)).toEqual(names);
});
