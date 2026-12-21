// TEST-PLAN 4.1 (17 minimum cases of PROBLEM §9) and 4.2 · single-TC run units (reset, then the TC's data).
import { test, expect, loginUI, submitUI, waitRowsFinal, rowData, expectStandardRow, showApi, consolePage } from '../lib/fixture.mjs';
import { file } from '../lib/env.mjs';
import { reset, as, waitFinal } from '../lib/api.mjs';

// staff1 sends one normal file through /submit, waits for the final status and checks "ทุกแถวมาตรฐาน".
async function oneFile(page, name, kind, expected) {
  await reset();
  await loginUI(page, 'staff1');
  const r = await submitUI(page, [file(name, kind)]);
  expect(r.ok, `submit: ${JSON.stringify(r)}`).toBe(true);
  expect(r.http).toBe(201);
  await waitRowsFinal(page, [name]);
  await page.locator(`[data-testid="result-row"][data-item="${name}"]`).first().scrollIntoViewIfNeeded();
  const d = await rowData(page, name);
  expectStandardRow(d, expected, 'U1');
  return d;
}

const CASES = [
  ['TC-R1-1', 'R1 ใต้เส้น T = 16', 'c15_b0_t0.jpg', 'jpg_640x640.jpg', 'OK'],
  ['TC-R1-2', 'R1 เท่ากับเส้น T = 16', 'c16_b0_t0.jpg', 'jpg_640x640.jpg', 'WARN'],
  ['TC-R1-3', 'R1 เหนือเส้น T = 16', 'c17_b0_t0.jpg', 'jpg_640x640.jpg', 'WARN'],
  ['TC-R1-4', 'R1 ใต้เส้น T = 31', 'c30_b0_t0.jpg', 'jpg_640x640.jpg', 'WARN'],
  ['TC-R1-5', 'R1 เท่ากับเส้น T = 31', 'c31_b0_t0.jpg', 'jpg_640x640.jpg', 'ALERT'],
  ['TC-R1-6', 'R1 เหนือเส้น T = 31', 'c32_b0_t0.jpg', 'jpg_640x640.jpg', 'ALERT'],
  ['TC-R2-1', 'R2 ใต้เส้น 40%', 'c7_b3_t0.jpg', 'jpg_640x640.jpg', 'OK'],
  ['TC-R2-2', 'R2 เท่ากับเส้น 40%', 'c6_b4_t0.jpg', 'jpg_640x640.jpg', 'OK'],
  ['TC-R2-3', 'R2 เหนือเส้น 40%', 'c5_b5_t0.jpg', 'jpg_640x640.jpg', 'WARN'],
  ['TC-R3-1', 'R3 ใต้เส้น truck = 8', 'c9_b0_t7.jpg', 'jpg_640x640.jpg', 'WARN'],
  ['TC-R3-2', 'R3 เท่ากับเส้น truck = 8', 'c8_b0_t8.jpg', 'jpg_640x640.jpg', 'ALERT'],
  ['TC-R3-3', 'R3 เหนือเส้น truck = 8', 'c7_b0_t9.jpg', 'jpg_640x640.jpg', 'ALERT'],
  ['TC-R4-1', 'R4 ด้านสั้น 319', 'c5_b0_t0.jpg', 'jpg_640x319.jpg', 'INVALID'],
  ['TC-R4-2', 'R4 ด้านสั้น 320', 'c5_b0_t0.jpg', 'jpg_640x320.jpg', 'OK'],
  ['TC-R4-3', 'R4 ด้านสั้น 321', 'c5_b0_t0.jpg', 'jpg_640x321.jpg', 'OK'],
  ['TC-PRI-1', 'G7 หลายกติกาชนกัน (R2 WARN · R3 ALERT · R4 INVALID)', 'c2_b0_t8.jpg', 'jpg_640x319.jpg', 'INVALID'],
  // 4.2
  ['TC-R2-4', 'R2 ไม่ใช้เมื่อ T = 0', 'c0_b0_t0.jpg', 'jpg_640x640.jpg', 'OK'],
  ['TC-R2-5', 'R2 เลื่อนเป็น WARN แม้ T < 16', 'c0_b1_t0.jpg', 'jpg_640x640.jpg', 'WARN'],
  ['TC-R3-4', 'R3 ชนะ R2 แม้ T < 16', 'c0_b0_t8.jpg', 'jpg_640x640.jpg', 'ALERT'],
  ['TC-R4-4', 'ด้านสั้นเป็นความกว้าง 319 × 640', 'c5_b0_t0_w.jpg', 'jpg_319x640.jpg', 'INVALID'],
  ['TC-R4-5', 'อ่านขนาดจาก PNG (IHDR) 640 × 319', 'c5_b0_t0.png', 'png_640x319.png', 'INVALID'],
  ['TC-R4-6', 'JPEG ที่อ่านขนาดไม่ได้ (มี ffd8ff ไม่มี SOF) → รับแล้ว INVALID', 'c5_b0_t0_trunc.jpg', 'jpg_trunc.jpg', 'INVALID'],
  ['TC-PRI-2', 'R1 ALERT แพ้ R4', 'c31_b0_t0.jpg', 'jpg_640x319.jpg', 'INVALID'],
];

for (const [id, title, name, kind, expected] of CASES) {
  test(`${id} ${title} · ${name} → ${expected} @E2E`, async ({ page }) => {
    await oneFile(page, name, kind, expected);
  });
}

test('TC-MOCK-1 ชื่อไฟล์ไม่ตรงรูปแบบ → ค่าตั้งต้น c5_b0_t0 @E2E', async ({ page }) => {
  await oneFile(page, 'photo.jpg', 'jpg_640x640.jpg', 'OK');
  const r = await showApi(page, '/api/items');
  expect(r.status).toBe(200);
  const it = r.body.items.find(x => x.item === 'photo.jpg');
  expect(it.answer).toEqual({ car: 5, bus: 0, truck: 0 });
});

test('TC-MOCK-2 ชื่อมีข้อความต่อท้าย c12_b1_t3_a.jpg → WARN @E2E', async ({ page }) => {
  await oneFile(page, 'c12_b1_t3_a.jpg', 'jpg_640x640.jpg', 'WARN');
  const r = await showApi(page, '/api/items');
  expect(r.body.items.find(x => x.item === 'c12_b1_t3_a.jpg').answer).toEqual({ car: 12, bus: 1, truck: 3 });
});

test('TC-MOCK-3 ไม่สนตัวพิมพ์ทั้งชื่อและนามสกุล C16_B0_T0.JPG → WARN @E2E', async ({ page }) => {
  await oneFile(page, 'C16_B0_T0.JPG', 'jpg_640x640.jpg', 'WARN');
});

test('TC-ANS-1 กรอบหลอก conf 0.12 ของ mock ไม่ถูกนับ (GET /api/items · reviewer1) @API', async ({ page }) => {
  await reset();
  const staff = await as('staff1');
  const s = await staff.submit([file('c3_b2_t1.jpg')]);
  await waitFinal(1);
  await loginUI(page, 'reviewer1');
  const r = await showApi(page, '/api/items');   // the JSON answer is what the GIF shows
  const it = r.body.items.find(x => x.item === 'c3_b2_t1.jpg');
  const c = await consolePage(page, 'TC-ANS-1 · staff1 POST /api/batches c3_b2_t1.jpg → reviewer1 GET /api/items');
  await c.log(`POST /api/batches → ${s.status} ${JSON.stringify(s.body)}`);
  await c.log(`GET /api/items → ${r.status} · ${JSON.stringify({ item: it.item, status: it.status, answer: it.answer })}`);
  const ok1 = await c.check('answer = {"car":3,"bus":2,"truck":1} (กรอบหลอก conf 0.12 ไม่ถูกนับ · ไม่ใช่ car 4)', it.answer.car === 3 && it.answer.bus === 2 && it.answer.truck === 1, JSON.stringify(it.answer));
  const ok2 = await c.check('สถานะ WARN (H 50%)', it.status === 'WARN', it.status);
  expect(s.status).toBe(201);
  expect([ok1, ok2]).toEqual([true, true]);
});
