# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: 03-rules.spec.mjs >> TC-MOCK-3 ไม่สนตัวพิมพ์ทั้งชื่อและนามสกุล C16_B0_T0.JPG → WARN @E2E
- Location: hw/test/e2e/tests/03-rules.spec.mjs:67:1

# Error details

```
Error: data-status

expect(received).toBe(expected) // Object.is equality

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
        - generic [ref=f2e12]: staff1 · ผู้ส่งงาน · U1
        - button "ออกจากระบบ" [ref=f2e13] [cursor=pointer]
    - main [ref=f2e14]:
      - heading "ผลการนับรถ" [level=1] [ref=f2e15]
      - paragraph [ref=f2e16]: ทั้งหมด 1 รายการ · รายการใหม่อยู่บน · ปรับปรุงทุก 1 วินาที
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
            - cell "C16_B0_T0.JPG" [ref=f2e34]
            - cell "U1" [ref=f2e35]
            - cell "ปกติ" [ref=f2e36]
            - cell "ปกติ" [ref=f2e37]
            - cell "ปกติ" [ref=f2e39]
            - cell "รถยนต์ 16 · รถบัส 0 · รถบรรทุก 0" [ref=f2e40]
            - cell "1" [ref=f2e41]
            - cell "1" [ref=f2e42]
            - cell "127.0.0.1:8201" [ref=f2e43]
            - cell "49e936e56a695508f27bed8c3593d025" [ref=f2e44]
            - cell "2026-12-21 13:21:34" [ref=f2e45]
    - contentinfo [ref=f2e46]: hw-12a-xxxxxx · mock · 41330d5 · 2026-12-21T06:21:34Z
  - alert [ref=f2e47]
```

# Test source

```ts
  18  |       baseURL: BASE, viewport: VIEW, locale: 'th-TH', timezoneId: 'Asia/Bangkok', acceptDownloads: true,
  19  |       recordVideo: { dir: tmp, size: VIEW },
  20  |     });
  21  |     const page = await context.newPage();
  22  |     await use(page);
  23  |     await sleep(600); // last state stays visible in the GIF
  24  |     const video = page.video();
  25  |     await context.close();
  26  |     const id = tcId(testInfo.title);
  27  |     if (video && id) {
  28  |       await video.saveAs(path.join(VIDEO_DIR, `${id}.webm`));
  29  |       await video.delete();
  30  |       fs.writeFileSync(path.join(VIDEO_DIR, `${id}.json`), JSON.stringify({
  31  |         id, title: testInfo.title, status: testInfo.status, expected: testInfo.expectedStatus,
  32  |         duration_ms: testInfo.duration, error: testInfo.error ? String(testInfo.error.message).slice(0, 800) : null,
  33  |         annotations: testInfo.annotations,
  34  |       }));
  35  |     }
  36  |   },
  37  | });
  38  | 
  39  | // ---------- UI helpers (data-testid only, CONTRACT section 5) ----------
  40  | 
  41  | export async function loginUI(page, user, password = PASSWORD) {
  42  |   await page.context().clearCookies();
  43  |   await page.goto('/login');
  44  |   await page.getByTestId('login-username').fill(user);
  45  |   await page.getByTestId('login-password').fill(password);
  46  |   await page.getByTestId('login-submit').click();
  47  |   if (password === PASSWORD) await page.waitForURL(u => u.pathname === HOME[user], { timeout: 15000 });
  48  | }
  49  | 
  50  | // Upload through /submit. Returns {ok, accepted, code, text, retryAfter}.
  51  | export async function submitUI(page, list, { urgent = false } = {}) {
  52  |   if (new URL(page.url()).pathname !== '/submit') await page.goto('/submit');
  53  |   if (list.length) await page.getByTestId('submit-files').setInputFiles(list);
  54  |   if (urgent) await page.getByTestId('submit-urgent').check();
  55  |   let r = null, body = null;
  56  |   const onResp = async res => {
  57  |     if (res.url().endsWith('/api/batches') && res.request().method() === 'POST') { r = res; try { body = await res.json(); } catch { /* not json */ } }
  58  |   };
  59  |   page.on('response', onResp);
  60  |   await page.getByTestId('submit-send').click();
  61  |   const okLoc = page.getByTestId('submit-ok'), errLoc = page.getByTestId('submit-error');
  62  |   await expect(okLoc.or(errLoc)).toBeVisible({ timeout: 30000 });
  63  |   await sleep(300);
  64  |   page.off('response', onResp);
  65  |   const http = r && r.status();
  66  |   if (await okLoc.isVisible()) return { ok: true, http, body, accepted: Number(await okLoc.getAttribute('data-accepted')), text: await okLoc.innerText() };
  67  |   return { ok: false, http, body, code: await errLoc.getAttribute('data-code'), text: await errLoc.innerText(), retryAfter: await errLoc.getAttribute('data-retry-after') };
  68  | }
  69  | 
  70  | // API call from inside the page session (same cookie); returns {status, body, headers}.
  71  | export async function pageApi(page, method, url, data) {
  72  |   const r = method === 'GET' ? await page.request.get(url) : await page.request.post(url, data === undefined ? {} : { data });
  73  |   let body = null; try { body = await r.json(); } catch { /* not json */ }
  74  |   return { status: r.status(), body, headers: r.headers() };
  75  | }
  76  | 
  77  | // Show a JSON API answer in the recorded page (evidence for API-level checks).
  78  | export async function showApi(page, url) {
  79  |   const r = await page.goto(url);
  80  |   let body = null; try { body = JSON.parse(await page.locator('body').innerText()); } catch { /* not json */ }
  81  |   await sleep(600);
  82  |   return { status: r.status(), body };
  83  | }
  84  | 
  85  | export async function overrideUI(page, name, status, reason) {
  86  |   const row = page.locator(rowSel(name)).first();
  87  |   await row.getByTestId('override-open').click();
  88  |   await page.getByTestId('override-status').selectOption(status);
  89  |   await page.getByTestId('override-reason').fill(reason);
  90  |   await page.getByTestId('override-submit').click();
  91  |   const err = page.getByTestId('override-error'), dlg = page.getByTestId('override-dialog');
  92  |   await expect.poll(async () => (await err.isVisible()) || !(await dlg.isVisible()), { timeout: 15000 }).toBe(true);
  93  |   await sleep(400);
  94  |   return (await err.isVisible()) ? { ok: false, text: await err.innerText() } : { ok: true };
  95  | }
  96  | 
  97  | export const rowSel = name => `[data-testid="result-row"][data-item="${name}"]`;
  98  | 
  99  | export async function rowData(page, name) {
  100 |   return page.locator(rowSel(name)).first().evaluate(el => ({ ...el.dataset }));
  101 | }
  102 | 
  103 | export async function allRows(page) {
  104 |   return page.locator('[data-testid="result-row"]').evaluateAll(els => els.map(el => ({ ...el.dataset })));
  105 | }
  106 | 
  107 | // Open /results and wait (page polls every 1 s) until every listed item has a final status.
  108 | export async function waitRowsFinal(page, names, timeout = 60000) {
  109 |   if (new URL(page.url()).pathname !== '/results') await page.goto('/results');
  110 |   await expect.poll(async () => {
  111 |     const rows = await allRows(page);
  112 |     return names.every(n => rows.some(r => r.item === n && FINAL.includes(r.status)));
  113 |   }, { timeout, intervals: [500] }).toBe(true);
  114 | }
  115 | 
  116 | // "ทุกแถวมาตรฐาน" (TEST-PLAN section 2)
  117 | export function expectStandardRow(d, status, unit = 'U1') {
> 118 |   expect(d.status, 'data-status').toBe(status);
      |                                   ^ Error: data-status
  119 |   expect(d.originalStatus, 'data-original-status').toBe(status);
  120 |   expect(d.attempts, 'data-attempts').toBe('1');
  121 |   expect(d.urgent, 'data-urgent').toBe('false');
  122 |   expect(d.unit, 'data-unit').toBe(unit);
  123 |   expect(Number(d.seq) >= 1 && /^\d+$/.test(d.seq), `data-seq=${d.seq}`).toBe(true);
  124 |   expect(d.upstream, 'data-upstream').toMatch(/^127\.0\.0\.1:8[12]01$/);
  125 |   expect(d.requestId, 'data-request-id').toMatch(/^[0-9a-f]{32}$/);
  126 | }
  127 | 
  128 | // ---------- run-output page for API / UNIT / SCR / SYS cases (TEST-PLAN section 2: GIF of the run) ----------
  129 | 
  130 | export class Console {
  131 |   constructor(page, title) { this.page = page; this.title = title; }
  132 |   async open() {
  133 |     await this.page.setContent(`<!doctype html><html lang="th"><head><meta charset="utf-8"><style>
  134 |       body{margin:0;background:#0f172a;color:#e2e8f0;font:15px/1.45 "Garuda","Loma",monospace}
  135 |       h1{margin:0;padding:10px 14px;background:#1e293b;font-size:17px;color:#fbbf24}
  136 |       #log{padding:8px 14px;white-space:pre-wrap;word-break:break-all}
  137 |       .ok{color:#4ade80}.bad{color:#f87171}.dim{color:#94a3b8}.cmd{color:#7dd3fc}
  138 |     </style></head><body><h1></h1><div id="log"></div></body></html>`);
  139 |     await this.page.locator('h1').evaluate((el, t) => { el.textContent = t; }, this.title);
  140 |     return this;
  141 |   }
  142 |   async log(text, cls = '', pause = 250) {
  143 |     await this.page.evaluate(([t, c]) => {
  144 |       const d = document.createElement('div'); d.textContent = t; if (c) d.className = c;
  145 |       const log = document.getElementById('log'); log.appendChild(d);
  146 |       while (log.scrollHeight > window.innerHeight - 50 && log.children.length > 1) log.removeChild(log.firstChild);
  147 |     }, [String(text), cls]);
  148 |     if (pause) await sleep(pause);
  149 |   }
  150 |   async check(label, cond, detail = '') {
  151 |     await this.log(`${cond ? 'PASS' : 'FAIL'}  ${label}${detail ? '  · ' + detail : ''}`, cond ? 'ok' : 'bad');
  152 |     return cond;
  153 |   }
  154 | }
  155 | export const consolePage = (page, title) => new Console(page, title).open();
  156 | 
```