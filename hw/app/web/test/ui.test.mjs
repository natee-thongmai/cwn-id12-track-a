// B06 · UI contract checks (WEB-SPEC §4 · CONTRACT §5).
// Static checks need only node: they read the page sources as text.
// The render checks run when `next build` output and react-dom exist (docker build / CI) and skip otherwise.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { existsSync, readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { filterResults } from '../components/filter-results.mjs';

const root = new URL('..', import.meta.url);
const read = path => readFileSync(new URL(path, root), 'utf8');
const index = read('pages/index.jsx');
const stamp = read('components/BuildStamp.jsx');
const notFound = read('pages/404.jsx');
const server = read('server.mjs');
const ui = index + stamp;

// Opening JSX tag that carries data-testid="<id>" (skips over {...} and quoted attribute values).
function openingTag(src, id) {
  const at = src.indexOf(`data-testid="${id}"`);
  assert.notEqual(at, -1, `missing data-testid="${id}"`);
  const start = src.lastIndexOf('<', at);
  let depth = 0, quote = null;
  for (let i = start; i < src.length; i++) {
    const c = src[i];
    if (quote) { if (c === quote) quote = null; continue; }
    if (c === '"' || c === "'" || c === '`') quote = c;
    else if (c === '{') depth++;
    else if (c === '}') depth--;
    else if (c === '>' && depth === 0) return src.slice(start, i + 1);
  }
  throw new Error(`unterminated tag for ${id}`);
}
const hasAttrs = (tag, attrs) => { for (const a of attrs) assert.match(tag, new RegExp(`\\s${a}=`), `${a} missing in ${tag.slice(0, 40)}…`); };
function fnBody(src, name) {
  const start = src.indexOf(`function ${name}(`);
  assert.notEqual(start, -1, `function ${name} not found`);
  const next = src.indexOf('\nfunction ', start + 1), exp = src.indexOf('\nexport ', start + 1);
  return src.slice(start, Math.min(...[next, exp, src.length].filter(x => x > 0)));
}

test('every data-testid of WEB-SPEC §4 is present', () => {
  const ids = ['login-username', 'login-password', 'login-submit', 'login-error',
    'submit-files', 'submit-urgent', 'submit-send', 'submit-error',
    'result-row', 'override-open', 'override-status', 'override-reason', 'override-submit', 'override-error',
    'report-date', 'report-row', 'report-export-csv', 'telemetry-pending', 'upstream-row', 'build-stamp'];
  for (const id of ids) assert.ok(ui.includes(`data-testid="${id}"`), id);
});

test('input elements have the required types', () => {
  assert.match(openingTag(index, 'login-password'), /type="password"/);
  assert.match(openingTag(index, 'login-submit'), /type="submit"/);
  const files = openingTag(index, 'submit-files');
  assert.match(files, /^<input/); assert.match(files, /type="file"/); assert.match(files, /\smultiple[\s>]/);
  assert.match(openingTag(index, 'submit-urgent'), /type="checkbox"/);
  assert.match(openingTag(index, 'report-date'), /^<input[\s\S]*type="date"/);
  assert.match(openingTag(index, 'override-status'), /^<select/);
  assert.match(index, /OVERRIDE_CHOICES = \['OK', 'WARN', 'ALERT', 'INVALID'\]/);
  const csv = openingTag(index, 'report-export-csv');
  assert.match(csv, /^<a/); assert.match(csv, /href=\{`\/api\/report\.csv\?date=\$\{encodeURIComponent\(date\)\}`\}/); assert.match(csv, /\sdownload[=\s>]/);
});

test('row elements carry every data-* attribute of WEB-SPEC §4 and CONTRACT §5.2', () => {
  hasAttrs(openingTag(index, 'result-row'), ['data-item', 'data-unit', 'data-urgent', 'data-status', 'data-original-status', 'data-seq', 'data-attempts', 'data-upstream', 'data-request-id', 'data-id']);
  hasAttrs(openingTag(index, 'report-row'), ['data-unit', 'data-ok-rate', 'data-alert', 'data-total', 'data-n-ok', 'data-n-warn', 'data-n-alert', 'data-n-invalid', 'data-n-error', 'data-date']);
  hasAttrs(openingTag(index, 'upstream-row'), ['data-upstream', 'data-state', 'data-count']);
  hasAttrs(openingTag(index, 'telemetry-pending'), ['data-value']);
  hasAttrs(openingTag(stamp, 'build-stamp'), ['data-tag', 'data-mode', 'data-commit', 'data-utc', 'data-instance']);
  assert.match(openingTag(index, 'result-row'), /data-urgent=\{item\.urgent \? 'true' : 'false'\}/);
  assert.match(openingTag(index, 'report-row'), /data-alert=\{row\.alert_flag === 'red' \? 'red' : 'none'\}/);
  assert.match(openingTag(index, 'upstream-row'), /data-state=\{u\.state === 'down' \? 'down' : 'up'\}/);
});

test('error elements render only when there is a message', () => {
  for (const id of ['login-error', 'submit-error', 'override-error']) {
    const line = index.split('\n').find(l => l.includes(`data-testid="${id}"`));
    assert.match(line, /\{error && </, id);
  }
});

test('/results is not paginated, polls every second and shows override-open only to reviewers', () => {
  const body = fnBody(index, 'ResultsView');
  assert.match(body, /\{visibleItems\.map\(item =>/);
  assert.doesNotMatch(body, /\.slice\(|limit|page=|offset/i);
  assert.match(body, /usePoll\(refresh, 1000\)/);
  assert.match(body, /const canOverride = !!me && me\.role === 'reviewer';/);
  assert.match(body, /\{canOverride && \(\s*<td>\s*<button[^>]*data-testid="override-open"/);
  assert.match(openingTag(index, 'override-open'), /disabled=\{!FINAL\.includes\(item\.status\)\}/);
  assert.match(server, /ORDER BY i\.id DESC'/, 'API must return newest first without LIMIT');
  assert.doesNotMatch(server.match(/path==='\/api\/items'[^\n]*/)[0], /LIMIT/);
});

test('status filter preserves order and all matching rows without pagination', () => {
  const items = Array.from({length: 610}, (_, id) => ({id, status: id % 2 ? 'WARN' : 'OK'}));
  assert.deepEqual(filterResults(items, 'ALL'), items);
  assert.deepEqual(filterResults(items, 'WARN'), items.filter(item => item.status === 'WARN'));
  assert.equal(filterResults(items, 'WARN').length, 305);
  assert.deepEqual(filterResults(items, 'ERROR'), []);
  assert.match(index, /data-testid="results-status-filter"/);
});

test('build-stamp is at the bottom of every page, including 404 and the server 403 page', () => {
  assert.match(fnBody(index, 'Layout'), /<\/main>\s*<BuildStamp initial=\{build\} \/>\s*<\/div>/);
  assert.match(index, /import BuildStamp from '\.\.\/components\/BuildStamp'/);
  assert.match(notFound, /<BuildStamp \/>/);
  assert.match(server, /data-testid="forbidden-message"[\s\S]*data-testid="build-stamp"/);
  assert.match(stamp, /\[tag, mode, commit, utc\]\.join\(' · '\)/);
  assert.match(stamp, /` · vast:\$\{instance\}`/);
  assert.match(stamp, /setInterval\(\(\) => setUtc\(utcSeconds\(Date\.now\(\) \+ offset\.current\)\), 1000\)/);
});

test('page guard: same role table as server.mjs, 401 → /login, wrong role → 403', () => {
  const pageRoles = Function(`return ${index.match(/const VIEW_ROLES = (\{[^\n]*\});/)[1]}`)();
  const serverRoles = Function(`return ${server.match(/const pages=(\{[^;]*?\});/)[1]}`)();
  assert.deepEqual(Object.fromEntries(Object.entries(serverRoles).map(([k, v]) => [k.slice(1), v])), pageRoles);
  const gssp = index.slice(index.indexOf('export async function getServerSideProps'), index.indexOf('// ---------- shared layout'));
  assert.match(gssp, /me\.status === 401\) return \{ redirect: \{ destination: '\/login', permanent: false \} \}/);
  assert.match(gssp, /!VIEW_ROLES\[view\]\.includes\(me\.body\.role\)[\s\S]*ctx\.res\.statusCode = 403/);
  assert.match(index, /data-testid="forbidden-message">ไม่มีสิทธิ์เข้าหน้านี้</);
  for (const view of ['submit', 'results', 'report', 'telemetry']) assert.match(server, new RegExp(`'/${view}':\\[`), view);
});

test('next.config rewrites all five paths to the single page', async () => {
  const config = (await import(new URL('next.config.mjs', root))).default;
  const rewrites = await config.rewrites();
  assert.deepEqual(rewrites.map(r => r.source), ['/login', '/submit', '/results', '/report', '/telemetry']);
  for (const r of rewrites) assert.equal(r.destination, `/?view=${r.source.slice(1)}`);
});

test('user-facing text is Thai', () => {
  const messages = index.slice(index.indexOf('const MESSAGES = {'), index.indexOf('};', index.indexOf('const MESSAGES = {')));
  for (const line of messages.split('\n').filter(l => /^\s+[A-Z0-9_]+:/.test(l))) assert.match(line, /[฀-๿]/, line);
  for (const title of ['เข้าสู่ระบบ', 'ส่งงาน', 'ผลการนับรถ', 'รายงานรายวัน', 'สถานะระบบ']) assert.ok(index.includes(`'${title}'`), title);
  assert.match(read('pages/_document.jsx'), /<Html lang="th">/);
});

// ---------- rendered checks (need `npm install` + `next build`) ----------

const compiled = new URL('.next/server/pages/index.js', root);
const require = createRequire(new URL('package.json', root));
let renderToString = null, h = null;
try { if (existsSync(compiled)) { ({ renderToString } = require('react-dom/server')); h = require('react').createElement; } } catch {}
const built = !!renderToString;

function page() { return require(compiled.pathname).default; }
const count = (html, id) => html.split(`data-testid="${id}"`).length - 1;
const build = { tag: 'hw-12a-test', mode: 'mock', commit: 'abcdef1', utc: '2026-12-21T05:00:00.000Z', instance: '' };
const rows = Array.from({ length: 305 }, (_, i) => ({
  id: 305 - i, item: `c${i}_b0_t0_a.jpg`, unit: i % 2 ? 'U2' : 'U1', urgent: i % 3 === 0,
  status: i % 5 ? 'OK' : 'QUEUED', original_status: i % 5 ? 'OK' : null, seq: i % 5 ? i : null,
  attempts: i % 5 ? 1 : 0, upstream: i % 5 ? '127.0.0.1:8101' : null, request_id: i % 5 ? `r${i}` : null,
  received_at: '2026-12-21T05:00:00.000Z', answer: null, override: null,
}));

test('rendered /results shows all 305 rows unpaged; override-open only for reviewer', { skip: !built && 'next build output or react-dom not present' }, () => {
  const Page = page();
  const reviewer = renderToString(h(Page, { view: 'results', today: '2026-12-21', build, me: { username: 'reviewer1', role: 'reviewer', unit: null }, initial: { items: rows } }));
  assert.equal(count(reviewer, 'result-row'), 305);
  assert.equal(count(reviewer, 'override-open'), 305);
  assert.match(reviewer, /data-item="c0_b0_t0_a.jpg"[^>]*data-unit="U1"[^>]*data-urgent="true"[^>]*data-status="QUEUED"[^>]*data-original-status=""[^>]*data-seq=""[^>]*data-attempts="0"/);
  assert.match(reviewer, /data-testid="build-stamp"[^>]*data-tag="hw-12a-test"[^>]*>hw-12a-test · mock · abcdef1 · 2026-12-21T05:00:00Z</);
  const staff = renderToString(h(Page, { view: 'results', today: '2026-12-21', build, me: { username: 'staff1', role: 'staff', unit: 'U1' }, initial: { items: rows } }));
  assert.equal(count(staff, 'result-row'), 305);
  assert.equal(count(staff, 'override-open'), 0);
});

test('rendered pages: login, submit, report, telemetry, forbidden', { skip: !built && 'next build output or react-dom not present' }, () => {
  const Page = page();
  const html = props => renderToString(h(Page, { today: '2026-12-21', build, ...props }));
  const login = html({ view: 'login' });
  for (const id of ['login-username', 'login-password', 'login-submit', 'build-stamp']) assert.equal(count(login, id), 1, id);
  assert.equal(count(login, 'login-error'), 0);
  const submit = html({ view: 'submit', me: { username: 'staff1', role: 'staff', unit: 'U1' } });
  for (const id of ['submit-files', 'submit-urgent', 'submit-send', 'build-stamp']) assert.equal(count(submit, id), 1, id);
  const report = html({ view: 'report', me: { username: 'reviewer1', role: 'reviewer', unit: null }, initial: { date: '2026-12-21', threshold: '70.0', rows: [
    { unit: 'U1', total: 74, ok: 51, warn: 22, alert: 0, invalid: 1, error: 0, ok_rate: '69.9', alert_flag: 'red' },
    { unit: 'U2', total: 0, ok: 0, warn: 0, alert: 0, invalid: 0, error: 0, ok_rate: 'NA', alert_flag: 'none' }] } });
  assert.equal(count(report, 'report-row'), 2);
  assert.match(report, /data-testid="report-date"[^>]*value="2026-12-21"|value="2026-12-21"[^>]*data-testid="report-date"/);
  assert.match(report, /data-unit="U1" data-ok-rate="69.9" data-alert="red" data-total="74" data-n-ok="51" data-n-warn="22" data-n-alert="0" data-n-invalid="1" data-n-error="0"/);
  assert.match(report, /data-unit="U2" data-ok-rate="NA" data-alert="none"/);
  const telemetry = html({ view: 'telemetry', me: { username: 'admin1', role: 'admin', unit: null }, initial: { pending: 200, dispatcher: { paused: true, urgent_streak: 0, last_seq: 0 }, upstreams: [
    { upstream: '127.0.0.1:8201', count: 3, state: 'down', last_status: 500, last_ok_at: null },
    { upstream: '127.0.0.1:8101', count: 7, state: 'up', last_status: 200, last_ok_at: null }] } });
  assert.match(telemetry, /data-testid="telemetry-pending" data-value="200">200</);
  assert.equal(count(telemetry, 'upstream-row'), 2);
  assert.ok(telemetry.indexOf('data-upstream="127.0.0.1:8101"') < telemetry.indexOf('data-upstream="127.0.0.1:8201"'));
  assert.match(telemetry, /data-upstream="127.0.0.1:8201" data-state="down" data-count="3"/);
  const forbidden = html({ view: 'report', me: { username: 'staff1', role: 'staff', unit: 'U1' }, forbidden: true });
  assert.equal(count(forbidden, 'forbidden-message'), 1);
  assert.equal(count(forbidden, 'report-row'), 0);
  assert.equal(count(forbidden, 'build-stamp'), 1);
});
