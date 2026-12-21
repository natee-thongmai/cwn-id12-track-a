import { test, expect, loginUI, consolePage } from '../lib/fixture.mjs';
import { Api, reset } from '../lib/api.mjs';
import { TEST_KEY } from '../lib/env.mjs';

test('TC-TAPI-1 test API requires key @API', async ({page}) => {
  const c = await consolePage(page, 'TC-TAPI-1 · reset authorization');
  const api = new Api();
  const a = await api.req('POST', '/api/test/reset');
  const b = await api.req('POST', '/api/test/reset', {headers:{'x-test-key':'wrong'}});
  const d = await api.req('POST', '/api/test/reset', {headers:{'x-test-key':TEST_KEY}});
  await c.log(`HTTP ${a.status}, ${b.status}, ${d.status}; ok=${d.body?.ok}`);
  expect([a.status,b.status,d.status]).toEqual([403,403,200]); expect(d.body?.ok).toBe(true);
});
test('TC-AUTH-1 wrong password @E2E', async ({page}) => {
  await reset(); await page.goto('/login');
  await page.getByTestId('login-username').fill('staff1'); await page.getByTestId('login-password').fill('wrong-pass');
  await page.getByTestId('login-submit').click(); await expect(page.getByTestId('login-error')).toContainText(/[ก-๙]/);
  await expect(page).toHaveURL(/\/login/); expect((await page.context().cookies()).some(c=>c.name==='rc_session')).toBe(false);
  const r=await new Api().req('POST','/api/login',{json:{username:'staff1',password:'wrong-pass'}}); expect(r.status).toBe(401); expect(r.body.error).toBe('BAD_CREDENTIALS');
});
test('TC-AUTH-2 four account homes @E2E', async ({page}) => {
  await reset(); for (const user of ['staff1','staff2','reviewer1','admin1']) await loginUI(page,user);
});
test('TC-AUTH-3 logout @E2E', async ({page}) => {
  await reset(); await loginUI(page,'staff1'); const res=await page.request.post('/api/logout'); expect(res.status()).toBe(200);
  await page.goto('/results'); await expect(page).toHaveURL(/\/login/); expect((await page.request.get('/api/me')).status()).toBe(401);
});
test('TC-G12-7 unauthenticated @E2E', async ({page}) => {
  await reset(); for (const p of ['/submit','/results','/report','/telemetry']) {await page.goto(p); await expect(page).toHaveURL(/\/login/);}
  const r=await page.request.get('/api/items'); expect(r.status()).toBe(401); expect((await r.json()).error).toBe('UNAUTHENTICATED');
});
test('TC-G12-3 admin cannot submit @E2E', async ({page}) => {
  await reset(); await loginUI(page,'admin1'); const view=await page.goto('/submit'); expect(view.status()).toBe(403);
  const r=await page.request.post('/api/batches'); expect(r.status()).toBe(403);
  const reviewer=await new Api().login('reviewer1'); expect((await reviewer.items()).length).toBe(0);
});
test('TC-G12-5 staff cannot access telemetry @E2E', async ({page}) => {
  await reset(); await loginUI(page,'staff1'); const view=await page.goto('/telemetry'); expect(view.status()).toBe(403);
  expect(await page.getByTestId('telemetry-pending').count()).toBe(0); expect((await page.request.get('/api/telemetry')).status()).toBe(403);
});
test('TC-G12-6 staff cannot access reports @E2E', async ({page}) => {
  await reset(); await loginUI(page,'staff1'); const view=await page.goto('/report'); expect(view.status()).toBe(403);
  for (const p of ['/api/report','/api/report.csv']) expect((await page.request.get(p)).status()).toBe(403);
});
test('TC-G12-8 reviewer cannot submit and admin cannot view results @API', async ({page}) => {
  await reset(); const reviewer=await new Api().login('reviewer1'); const admin=await new Api().login('admin1');
  const a=await reviewer.req('POST','/api/batches'); const b=await admin.req('GET','/api/items');
  await loginUI(page,'admin1'); const d=await page.goto('/results'); const c=await consolePage(page,'TC-G12-8 · role authorization'); await c.log(`HTTP ${a.status}, ${b.status}, ${d.status()}`);
  expect([a.status,b.status,d.status()]).toEqual([403,403,403]);
});
