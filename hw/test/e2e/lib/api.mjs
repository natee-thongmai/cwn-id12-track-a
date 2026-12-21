// Small HTTP client for setup steps and API-level checks (CONTRACT section 3.1).
import { BASE, TEST_KEY, PASSWORD, FINAL, sleep } from './env.mjs';

export class Api {
  constructor(user = null) { this.user = user; this.cookie = ''; }

  async req(method, path, { json, form, headers = {} } = {}) {
    const h = { ...headers };
    if (this.cookie) h.cookie = this.cookie;
    let body;
    if (json !== undefined) { h['content-type'] = 'application/json'; body = JSON.stringify(json); }
    if (form) body = form;
    const res = await fetch(BASE + path, { method, headers: h, body, redirect: 'manual' });
    const setCookie = res.headers.get('set-cookie');
    if (setCookie) {
      const m = setCookie.match(/rc_session=([^;]*)/);
      if (m) this.cookie = m[1] ? `rc_session=${m[1]}` : '';
    }
    const text = await res.text();
    let data = null;
    try { data = JSON.parse(text); } catch { /* CSV or HTML */ }
    return { status: res.status, headers: res.headers, body: data, text };
  }

  async login(user = this.user, password = PASSWORD) {
    this.user = user;
    const r = await this.req('POST', '/api/login', { json: { username: user, password } });
    if (r.status !== 200) throw new Error(`login ${user} -> ${r.status} ${r.text}`);
    return this;
  }

  // POST /api/batches with repeated `files` parts; `list` items come from env.file().
  async submit(list, urgent = false) {
    const form = new FormData();
    for (const f of list) form.append('files', new Blob([f.buffer], { type: f.mimeType }), f.name);
    if (urgent) form.append('urgent', 'true');
    return this.req('POST', '/api/batches', { form });
  }

  async items() {
    const r = await this.req('GET', '/api/items');
    if (r.status !== 200) throw new Error(`GET /api/items -> ${r.status}`);
    return r.body.items;
  }

  async telemetry() { return (await this.req('GET', '/api/telemetry')).body; }
}

export async function as(user) { return new Api(user).login(); }

export async function reset() {
  const r = await new Api().req('POST', '/api/test/reset', { headers: { 'x-test-key': TEST_KEY } });
  if (r.status !== 200) throw new Error(`reset -> ${r.status} ${r.text}`);
}
export async function dispatcher(paused) {
  const r = await new Api().req('POST', '/api/test/dispatcher', { headers: { 'x-test-key': TEST_KEY }, json: { paused } });
  if (r.status !== 200) throw new Error(`dispatcher -> ${r.status} ${r.text}`);
}

// Poll GET /api/items (reviewer sees every unit) every 500 ms until `count` items exist and all are final.
export async function waitFinal(count, { timeout = 60000, api = null, filter = () => true } = {}) {
  const viewer = api || await as('reviewer1');
  const t0 = Date.now();
  let items = [];
  while (Date.now() - t0 < timeout) {
    items = (await viewer.items()).filter(filter);
    if (items.length >= count && items.every(x => FINAL.includes(x.status))) return items;
    await sleep(500);
  }
  throw new Error(`timeout ${timeout} ms: ${items.filter(x => FINAL.includes(x.status)).length}/${count} final`);
}

export async function waitPending(value, timeout = 60000) {
  const admin = await as('admin1');
  const t0 = Date.now();
  let p;
  while (Date.now() - t0 < timeout) {
    p = (await admin.telemetry()).pending;
    if (p === value) return p;
    await sleep(300);
  }
  throw new Error(`pending stayed ${p}, expected ${value}`);
}

export async function waitHealth(timeout = 600000) {
  const t0 = Date.now();
  while (Date.now() - t0 < timeout) {
    try { const r = await fetch(BASE + '/api/health'); if (r.status === 200) return Date.now() - t0; } catch { /* starting */ }
    await sleep(1000);
  }
  throw new Error('health did not reach 200');
}
