// Playwright fixture: every test gets its own recorded 960 x 600 page; the video is kept as
// <VIDEO_DIR>/<TC-ID>.webm and later turned into hw/evidence/gif/<TC-ID>.gif by make_gifs.py.
import fs from 'node:fs';
import path from 'node:path';
import { test as base, expect } from 'playwright/test';
import { BASE, VIEW, VIDEO_DIR, FINAL, HOME, PASSWORD, ensureFixtures, sleep } from './env.mjs';

export { expect };

export const tcId = title => (title.match(/^(TC-[A-Z0-9]+-\d+)/) || [])[1];

export const test = base.extend({
  page: async ({ browser }, use, testInfo) => {
    ensureFixtures();
    const tmp = path.join(VIDEO_DIR, '.raw');
    fs.mkdirSync(tmp, { recursive: true });
    const context = await browser.newContext({
      baseURL: BASE, viewport: VIEW, locale: 'th-TH', timezoneId: 'Asia/Bangkok', acceptDownloads: true,
      recordVideo: { dir: tmp, size: VIEW },
    });
    const page = await context.newPage();
    await use(page);
    await sleep(600); // last state stays visible in the GIF
    const video = page.video();
    await context.close();
    const id = tcId(testInfo.title);
    if (video && id) {
      await video.saveAs(path.join(VIDEO_DIR, `${id}.webm`));
      await video.delete();
      fs.writeFileSync(path.join(VIDEO_DIR, `${id}.json`), JSON.stringify({
        id, title: testInfo.title, status: testInfo.status, expected: testInfo.expectedStatus,
        duration_ms: testInfo.duration, error: testInfo.error ? String(testInfo.error.message).slice(0, 800) : null,
        annotations: testInfo.annotations,
      }));
    }
  },
});

// ---------- UI helpers (data-testid only, CONTRACT section 5) ----------

export async function loginUI(page, user, password = PASSWORD) {
  await page.context().clearCookies();
  await page.goto('/login');
  await page.getByTestId('login-username').fill(user);
  await page.getByTestId('login-password').fill(password);
  await page.getByTestId('login-submit').click();
  if (password === PASSWORD) await page.waitForURL(u => u.pathname === HOME[user], { timeout: 15000 });
}

// Upload through /submit. Returns {ok, accepted, code, text, retryAfter}.
export async function submitUI(page, list, { urgent = false } = {}) {
  if (new URL(page.url()).pathname !== '/submit') await page.goto('/submit');
  if (list.length) await page.getByTestId('submit-files').setInputFiles(list);
  if (urgent) await page.getByTestId('submit-urgent').check();
  let r = null, body = null;
  const onResp = async res => {
    if (res.url().endsWith('/api/batches') && res.request().method() === 'POST') { r = res; try { body = await res.json(); } catch { /* not json */ } }
  };
  page.on('response', onResp);
  await page.getByTestId('submit-send').click();
  const okLoc = page.getByTestId('submit-ok'), errLoc = page.getByTestId('submit-error');
  await expect(okLoc.or(errLoc)).toBeVisible({ timeout: 30000 });
  await sleep(300);
  page.off('response', onResp);
  const http = r && r.status();
  if (await okLoc.isVisible()) return { ok: true, http, body, accepted: Number(await okLoc.getAttribute('data-accepted')), text: await okLoc.innerText() };
  return { ok: false, http, body, code: await errLoc.getAttribute('data-code'), text: await errLoc.innerText(), retryAfter: await errLoc.getAttribute('data-retry-after') };
}

// API call from inside the page session (same cookie); returns {status, body, headers}.
export async function pageApi(page, method, url, data) {
  const r = method === 'GET' ? await page.request.get(url) : await page.request.post(url, data === undefined ? {} : { data });
  let body = null; try { body = await r.json(); } catch { /* not json */ }
  return { status: r.status(), body, headers: r.headers() };
}

// Show a JSON API answer in the recorded page (evidence for API-level checks).
export async function showApi(page, url) {
  const r = await page.goto(url);
  let body = null; try { body = JSON.parse(await page.locator('body').innerText()); } catch { /* not json */ }
  await sleep(600);
  return { status: r.status(), body };
}

export async function overrideUI(page, name, status, reason) {
  const row = page.locator(rowSel(name)).first();
  await row.getByTestId('override-open').click();
  await page.getByTestId('override-status').selectOption(status);
  await page.getByTestId('override-reason').fill(reason);
  await page.getByTestId('override-submit').click();
  const err = page.getByTestId('override-error'), dlg = page.getByTestId('override-dialog');
  await expect.poll(async () => (await err.isVisible()) || !(await dlg.isVisible()), { timeout: 15000 }).toBe(true);
  await sleep(400);
  return (await err.isVisible()) ? { ok: false, text: await err.innerText() } : { ok: true };
}

export const rowSel = name => `[data-testid="result-row"][data-item="${name}"]`;

export async function rowData(page, name) {
  return page.locator(rowSel(name)).first().evaluate(el => ({ ...el.dataset }));
}

export async function allRows(page) {
  return page.locator('[data-testid="result-row"]').evaluateAll(els => els.map(el => ({ ...el.dataset })));
}

// Open /results and wait (page polls every 1 s) until every listed item has a final status.
export async function waitRowsFinal(page, names, timeout = 60000) {
  if (new URL(page.url()).pathname !== '/results') await page.goto('/results');
  await expect.poll(async () => {
    const rows = await allRows(page);
    return names.every(n => rows.some(r => r.item === n && FINAL.includes(r.status)));
  }, { timeout, intervals: [500] }).toBe(true);
}

// "ทุกแถวมาตรฐาน" (TEST-PLAN section 2)
export function expectStandardRow(d, status, unit = 'U1') {
  expect(d.status, 'data-status').toBe(status);
  expect(d.originalStatus, 'data-original-status').toBe(status);
  expect(d.attempts, 'data-attempts').toBe('1');
  expect(d.urgent, 'data-urgent').toBe('false');
  expect(d.unit, 'data-unit').toBe(unit);
  expect(Number(d.seq) >= 1 && /^\d+$/.test(d.seq), `data-seq=${d.seq}`).toBe(true);
  expect(d.upstream, 'data-upstream').toMatch(/^127\.0\.0\.1:8[12]01$/);
  expect(d.requestId, 'data-request-id').toMatch(/^[0-9a-f]{32}$/);
}

// ---------- run-output page for API / UNIT / SCR / SYS cases (TEST-PLAN section 2: GIF of the run) ----------

export class Console {
  constructor(page, title) { this.page = page; this.title = title; }
  async open() {
    await this.page.setContent(`<!doctype html><html lang="th"><head><meta charset="utf-8"><style>
      body{margin:0;background:#0f172a;color:#e2e8f0;font:15px/1.45 "Garuda","Loma",monospace}
      h1{margin:0;padding:10px 14px;background:#1e293b;font-size:17px;color:#fbbf24}
      #log{padding:8px 14px;white-space:pre-wrap;word-break:break-all}
      .ok{color:#4ade80}.bad{color:#f87171}.dim{color:#94a3b8}.cmd{color:#7dd3fc}
    </style></head><body><h1></h1><div id="log"></div></body></html>`);
    await this.page.locator('h1').evaluate((el, t) => { el.textContent = t; }, this.title);
    return this;
  }
  async log(text, cls = '', pause = 250) {
    await this.page.evaluate(([t, c]) => {
      const d = document.createElement('div'); d.textContent = t; if (c) d.className = c;
      const log = document.getElementById('log'); log.appendChild(d);
      while (log.scrollHeight > window.innerHeight - 50 && log.children.length > 1) log.removeChild(log.firstChild);
    }, [String(text), cls]);
    if (pause) await sleep(pause);
  }
  async check(label, cond, detail = '') {
    await this.log(`${cond ? 'PASS' : 'FAIL'}  ${label}${detail ? '  · ' + detail : ''}`, cond ? 'ok' : 'bad');
    return cond;
  }
}
export const consolePage = (page, title) => new Console(page, title).open();
