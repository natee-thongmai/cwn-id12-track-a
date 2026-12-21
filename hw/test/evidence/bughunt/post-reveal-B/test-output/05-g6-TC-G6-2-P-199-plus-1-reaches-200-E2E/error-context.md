# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: 05-g6.spec.mjs >> TC-G6-2 P 199 plus 1 reaches 200 @E2E
- Location: hw/test/e2e/tests/05-g6.spec.mjs:8:1

# Error details

```
TypeError: fetch failed
```

# Page snapshot

```yaml
- generic [active] [ref=e1]:
  - heading "TC-G6-2 · queue 199 → submit 1 → pending 200" [level=1] [ref=e2]
  - generic [ref=e3]:
    - generic [ref=e4]: P = 199; submit one normal image
    - generic [ref=e5]: HTTP 201; expected 201
    - generic [ref=e6]: PASS P = 200 · 200
```

# Test source

```ts
  1  | // Small HTTP client for setup steps and API-level checks (CONTRACT section 3.1).
  2  | import { BASE, TEST_KEY, PASSWORD, FINAL, sleep } from './env.mjs';
  3  | 
  4  | export class Api {
  5  |   constructor(user = null) { this.user = user; this.cookie = ''; }
  6  | 
  7  |   async req(method, path, { json, form, headers = {} } = {}) {
  8  |     const h = { ...headers };
  9  |     if (this.cookie) h.cookie = this.cookie;
  10 |     let body;
  11 |     if (json !== undefined) { h['content-type'] = 'application/json'; body = JSON.stringify(json); }
  12 |     if (form) body = form;
> 13 |     const res = await fetch(BASE + path, { method, headers: h, body, redirect: 'manual' });
     |                 ^ TypeError: fetch failed
  14 |     const setCookie = res.headers.get('set-cookie');
  15 |     if (setCookie) {
  16 |       const m = setCookie.match(/rc_session=([^;]*)/);
  17 |       if (m) this.cookie = m[1] ? `rc_session=${m[1]}` : '';
  18 |     }
  19 |     const text = await res.text();
  20 |     let data = null;
  21 |     try { data = JSON.parse(text); } catch { /* CSV or HTML */ }
  22 |     return { status: res.status, headers: res.headers, body: data, text };
  23 |   }
  24 | 
  25 |   async login(user = this.user, password = PASSWORD) {
  26 |     this.user = user;
  27 |     const r = await this.req('POST', '/api/login', { json: { username: user, password } });
  28 |     if (r.status !== 200) throw new Error(`login ${user} -> ${r.status} ${r.text}`);
  29 |     return this;
  30 |   }
  31 | 
  32 |   // POST /api/batches with repeated `files` parts; `list` items come from env.file().
  33 |   async submit(list, urgent = false) {
  34 |     const form = new FormData();
  35 |     for (const f of list) form.append('files', new Blob([f.buffer], { type: f.mimeType }), f.name);
  36 |     if (urgent) form.append('urgent', 'true');
  37 |     return this.req('POST', '/api/batches', { form });
  38 |   }
  39 | 
  40 |   async items() {
  41 |     const r = await this.req('GET', '/api/items');
  42 |     if (r.status !== 200) throw new Error(`GET /api/items -> ${r.status}`);
  43 |     return r.body.items;
  44 |   }
  45 | 
  46 |   async telemetry() { return (await this.req('GET', '/api/telemetry')).body; }
  47 | }
  48 | 
  49 | export async function as(user) { return new Api(user).login(); }
  50 | 
  51 | export async function reset() {
  52 |   const r = await new Api().req('POST', '/api/test/reset', { headers: { 'x-test-key': TEST_KEY } });
  53 |   if (r.status !== 200) throw new Error(`reset -> ${r.status} ${r.text}`);
  54 | }
  55 | export async function dispatcher(paused) {
  56 |   const r = await new Api().req('POST', '/api/test/dispatcher', { headers: { 'x-test-key': TEST_KEY }, json: { paused } });
  57 |   if (r.status !== 200) throw new Error(`dispatcher -> ${r.status} ${r.text}`);
  58 | }
  59 | 
  60 | // Poll GET /api/items (reviewer sees every unit) every 500 ms until `count` items exist and all are final.
  61 | export async function waitFinal(count, { timeout = 60000, api = null, filter = () => true } = {}) {
  62 |   const viewer = api || await as('reviewer1');
  63 |   const t0 = Date.now();
  64 |   let items = [];
  65 |   while (Date.now() - t0 < timeout) {
  66 |     items = (await viewer.items()).filter(filter);
  67 |     if (items.length >= count && items.every(x => FINAL.includes(x.status))) return items;
  68 |     await sleep(500);
  69 |   }
  70 |   throw new Error(`timeout ${timeout} ms: ${items.filter(x => FINAL.includes(x.status)).length}/${count} final`);
  71 | }
  72 | 
  73 | export async function waitPending(value, timeout = 60000) {
  74 |   const admin = await as('admin1');
  75 |   const t0 = Date.now();
  76 |   let p;
  77 |   while (Date.now() - t0 < timeout) {
  78 |     p = (await admin.telemetry()).pending;
  79 |     if (p === value) return p;
  80 |     await sleep(300);
  81 |   }
  82 |   throw new Error(`pending stayed ${p}, expected ${value}`);
  83 | }
  84 | 
  85 | export async function waitHealth(timeout = 600000) {
  86 |   const t0 = Date.now();
  87 |   while (Date.now() - t0 < timeout) {
  88 |     try { const r = await fetch(BASE + '/api/health'); if (r.status === 200) return Date.now() - t0; } catch { /* starting */ }
  89 |     await sleep(1000);
  90 |   }
  91 |   throw new Error('health did not reach 200');
  92 | }
  93 | 
```