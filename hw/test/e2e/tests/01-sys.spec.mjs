// RU-SYS (TEST-PLAN 2.2): must be the first RU of round A.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { test, expect, consolePage } from '../lib/fixture.mjs';
import { APP_DIR, PROJECT, REPO, sh, compose, sleep, BASE } from '../lib/env.mjs';

const CLONE_SRC = process.env.CLONE_SRC || path.join(REPO, '.local/clean-src');

test('TC-SYS-1 เปิดระบบใน clone สะอาด · health 200 ภายใน 600 วินาที @SYS', async ({ page }) => {
  test.setTimeout(900000);
  const c = await consolePage(page, 'TC-SYS-1 · git clone → cp .env.example .env → docker compose up -d --build → GET /api/health');
  const cloneRoot = path.resolve(APP_DIR, '../..');
  // Safety: only a scratch clone under <repo>/.local/ or the OS temp folder may be deleted and re-cloned.
  if (![path.join(REPO, '.local'), os.tmpdir()].some(d => cloneRoot.startsWith(d + path.sep))) throw new Error(`APP_DIR must be a clone under .local/ or ${os.tmpdir()} (got ${APP_DIR})`);
  await c.log(`$ docker compose -p ${PROJECT} down -v   # stop the previous stack`, 'cmd');
  try { compose('down', '-v', '--remove-orphans'); } catch (e) { await c.log(String(e.stderr || e).slice(0, 200), 'dim'); }
  await c.log(`$ rm -rf ${cloneRoot} && git clone ${CLONE_SRC} ${cloneRoot}`, 'cmd');
  fs.rmSync(cloneRoot, { recursive: true, force: true });
  sh('git', ['clone', '-q', CLONE_SRC, cloneRoot]);
  const head = sh('git', ['-C', cloneRoot, 'rev-parse', '--short=7', 'HEAD']).trim();
  await c.log(`clone HEAD = ${head}`, 'dim');
  await c.log('$ cd hw/app && cp .env.example .env', 'cmd');
  fs.copyFileSync(path.join(APP_DIR, '.env.example'), path.join(APP_DIR, '.env'));
  await c.log(`$ docker compose -p ${PROJECT} up -d --build`, 'cmd');
  const t0 = Date.now();
  let out = '';
  try { out = compose('up', '-d', '--build'); } catch (e) { out = String(e.stdout || '') + String(e.stderr || ''); }
  const upSeconds = (Date.now() - t0) / 1000;
  await c.log(`compose up finished in ${upSeconds.toFixed(1)} s`, 'dim');
  const t1 = Date.now();
  let code = 0, body = '';
  for (let i = 0; i < 121; i++) {
    try { const r = await fetch(BASE + '/api/health'); code = r.status; body = await r.text(); } catch { code = 0; }
    await c.log(`poll #${i + 1} t=${((Date.now() - t1) / 1000).toFixed(0)} s → ${code || 'no answer'} ${body}`, '', 0);
    if (code === 200) break;
    await sleep(5000);
  }
  const healthSeconds = (Date.now() - t1) / 1000;
  const status = sh('git', ['-C', cloneRoot, 'status', '--porcelain']).trim();
  await c.check('GET /api/health = 200 {"status":"ok"}', code === 200 && JSON.parse(body || '{}').status === 'ok', body);
  await c.check('ภายใน 600 วินาทีหลังคำสั่ง up จบ', healthSeconds <= 600, `${healthSeconds.toFixed(1)} s`);
  await c.check('ไม่แก้ไฟล์ใดใน clone (git status ว่าง · .env ถูก ignore)', status === '', status || 'clean');
  fs.mkdirSync(path.join(REPO, 'hw/test/evidence/sys'), { recursive: true });
  fs.writeFileSync(path.join(REPO, 'hw/test/evidence/sys/TC-SYS-1.json'), JSON.stringify({ clone_head: head, up_seconds: upSeconds, health_after_up_seconds: healthSeconds, health_status: code, body, git_status: status, at: new Date().toISOString() }, null, 1));
  expect(code).toBe(200);
  expect(healthSeconds).toBeLessThanOrEqual(600);
  expect(status).toBe('');
});

test('TC-SYS-2 ชื่อ service และพอร์ต · ค่า .env.example @SYS', async ({ page }) => {
  const c = await consolePage(page, 'TC-SYS-2 · docker compose config --services · ps · .env.example');
  const services = compose('config', '--services').trim().split('\n').sort();
  await c.log('$ docker compose config --services', 'cmd');
  await c.log(services.join('  '));
  const ps = compose('ps', '--format', '{{.Service}} {{.State}} {{.Publishers}}');
  await c.log('$ docker compose ps', 'cmd');
  for (const line of ps.trim().split('\n')) await c.log(line.slice(0, 140), '', 100);
  const env = fs.readFileSync(path.join(APP_DIR, '.env.example'), 'utf8');
  const want = ['AI_MODE=mock', 'ENABLE_TEST_API=1', 'TEST_KEY=hw-test-key', 'BUG_MODE=0', 'MOCK_DELAY_MS=200'];
  const okServices = JSON.stringify(services) === JSON.stringify(['db', 'mock-ai-0', 'mock-ai-1', 'nginx', 'web']);
  const mappedPort = compose('port', 'web', '3430').trim().split('\n');
  const okPort = mappedPort.some(line => /(?:^|:)3430$/.test(line)) && /^web running /m.test(ps);
  const missing = want.filter(w => !env.split('\n').includes(w));
  await c.check('service ครบ web db nginx mock-ai-0 mock-ai-1', okServices);
  await c.check('web ฟังที่ 3430', okPort);
  await c.check('.env.example มีค่าโหมดจำลองครบ 5 ค่า', missing.length === 0, missing.join(' ') || want.join(' · '));
  expect(okServices).toBe(true);
  expect(okPort).toBe(true);
  expect(missing).toEqual([]);
});
