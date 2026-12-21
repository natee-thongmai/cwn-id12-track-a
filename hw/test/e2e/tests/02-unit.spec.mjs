// RU-UNIT: pure functions / vectors / AI scripts on CPU. No web, no reset.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { test, expect, consolePage } from '../lib/fixture.mjs';
import { REPO, sh } from '../lib/env.mjs';

const WEB = path.join(REPO, 'hw/app/web');
const AI = path.join(REPO, 'hw/app/ai');
const run = (cmd, args, cwd) => {
  try { return { code: 0, out: sh(cmd, args, { cwd, stdio: ['ignore', 'pipe', 'pipe'], maxBuffer: 1 << 26 }) }; }
  catch (e) { return { code: e.status ?? 1, out: String(e.stdout || '') + String(e.stderr || '') }; }
};
const runAll = (cmd, args, cwd) => {  // stdout + stderr together (unittest prints to stderr)
  try { return { code: 0, out: sh('bash', ['-c', `${cmd} ${args.map(a => `'${a}'`).join(' ')} 2>&1`], { cwd, maxBuffer: 1 << 26 }) }; }
  catch (e) { return { code: e.status ?? 1, out: String(e.stdout || '') + String(e.stderr || '') }; }
};
const tail = (s, n = 14) => s.trim().split('\n').slice(-n);
const rules = () => import(path.join(WEB, 'lib/rules.mjs'));

test('TC-ANS-2 ฟังก์ชันกติกา JS ผ่าน vector ร่วม · countAnswer ที่ค่าขอบ @UNIT', async ({ page }) => {
  const c = await consolePage(page, 'TC-ANS-2 · node --test hw/app/web/test (rules-vectors.json) + countAnswer');
  await c.log('$ cd hw/app/web && node --test test/rules-vectors.test.mjs test/dispatcher.test.mjs', 'cmd');
  const r = run('node', ['--test', 'test/rules-vectors.test.mjs', 'test/dispatcher.test.mjs'], WEB);
  for (const l of tail(r.out, 10)) await c.log(l, '', 60);
  const fail = Number((r.out.match(/# fail (\d+)/) || [])[1] ?? -1), pass = Number((r.out.match(/# pass (\d+)/) || [])[1] ?? 0);
  const { countAnswer } = await rules();
  const raw = (boxes, t = 0.25) => ({ boxes, conf_threshold: t, imgsz: 640 });
  const a1 = countAnswer(raw([{ cls: 'car', conf: 0.25 }]));
  const a2 = countAnswer(raw([{ cls: 'car', conf: 0.2499 }]));
  const a3 = countAnswer(raw([{ cls: 'person', conf: 0.9 }, { cls: 'bus', conf: 0.9 }, { cls: 'truck', conf: 0.3 }]));
  await c.log(`countAnswer conf = threshold 0.25 → ${JSON.stringify(a1)}`);
  await c.log(`countAnswer conf 0.2499 (< threshold by 0.0001) → ${JSON.stringify(a2)}`);
  await c.log(`countAnswer cls person + bus + truck → ${JSON.stringify(a3)}`);
  const ok1 = await c.check('node --test: 0 ข้อล้ม', r.code === 0 && fail === 0 && pass > 0, `pass ${pass} · fail ${fail}`);
  const ok2 = await c.check('conf = threshold นับ', a1.car === 1);
  const ok3 = await c.check('ต่ำกว่า 0.0001 ไม่นับ', a2.car === 0);
  const ok4 = await c.check('cls อื่นไม่นับ', a3.car === 0 && a3.bus === 1 && a3.truck === 1);
  expect([ok1, ok2, ok3, ok4]).toEqual([true, true, true, true]);
});

test('TC-ANS-3 ฟังก์ชันกติกา Python ผ่าน vector ชุดเดียวกัน · ตรงกับ JS @UNIT', async ({ page }) => {
  const c = await consolePage(page, 'TC-ANS-3 · python3 -m unittest (hw/app/ai/eval: rules.py + rules-vectors.json)');
  await c.log('$ cd hw/app/ai/eval && python3 -m unittest test_rules_vectors -v', 'cmd');
  const r = runAll('python3', ['-m', 'unittest', 'test_rules_vectors', '-v'], path.join(AI, 'eval'));
  for (const l of tail(r.out, 10)) await c.log(l, '', 60);
  // cross-check: every rules vector evaluated by rules.py equals the JS result
  const vec = JSON.parse(fs.readFileSync(path.join(REPO, 'hw/test/vectors/rules-vectors.json'), 'utf8'));
  const list = (vec.vectors || vec.cases).filter(v => v.scope === 'rules');
  const js = await rules();
  const py = `import json,sys\nsys.path.insert(0,'.')\nimport rules\nout=[]\nfor v in json.load(open(sys.argv[1])):\n  f=getattr(rules,v['fn'],None)\n  try: out.append(f(*v['args']) if f else '__missing__')\n  except Exception as e: out.append('__error__ '+str(e))\nprint(json.dumps(out))`;
  const tmp = path.join(os.tmpdir(), `ans3-${process.pid}.json`);
  fs.writeFileSync(tmp, JSON.stringify(list.map(v => ({ fn: v.fn, args: v.args }))));
  const pr = run('python3', ['-c', py, tmp], path.join(AI, 'eval'));
  let pyOut = [];
  try { pyOut = JSON.parse(pr.out.trim().split('\n').pop()); } catch { /* reported below */ }
  const diffs = [], missing = [];
  list.forEach((v, i) => {
    const name = v.fn.replace(/_([a-z])/g, (_, ch) => ch.toUpperCase());
    if (pyOut[i] === '__missing__') { missing.push(v.fn); return; }
    const jsv = js[name](...v.args);
    if (JSON.stringify(jsv) !== JSON.stringify(pyOut[i])) diffs.push(`${v.id}: js=${JSON.stringify(jsv)} py=${JSON.stringify(pyOut[i])}`);
  });
  const compared = list.length - missing.length;
  await c.log(`JS vs Python: ${compared} vectors compared · ${diffs.length} differ · not in rules.py (JS-only functions): ${[...new Set(missing)].join(' ') || '-'}`);
  for (const d of diffs.slice(0, 6)) await c.log(d, 'bad');
  const ok1 = await c.check('unittest ผ่าน 100%', r.code === 0 && /\nOK/.test(r.out), (r.out.match(/Ran \d+ tests?/) || [''])[0]);
  const ok2 = await c.check('ค่าที่คืนตรงกับ JS ทุก vector ที่ rules.py มีฟังก์ชัน', diffs.length === 0 && compared > 0, `${compared} vectors`);
  expect([ok1, ok2]).toEqual([true, true]);
});

test('TC-G6-7 ตาราง Retry-After ระดับฟังก์ชัน g6Check @UNIT', async ({ page }) => {
  const c = await consolePage(page, 'TC-G6-7 · g6Check(P, n, urgent) · hw/app/web/lib/rules.mjs');
  const { g6Check } = await rules();
  const cases = [[180, 20, false, 'ok'], [180, 21, false, 60], [180, 28, false, 60], [180, 29, false, 120], [190, 26, false, 120], [190, 27, false, 180], [295, 5, true, 'ok']];
  const res = [];
  for (const [p, n, u, want] of cases) {
    const r = g6Check(p, n, u);
    const got = r.ok ? 'ok' : r.retry_after;
    res.push(await c.check(`g6Check(${p}, ${n}, ${u}) · P+n=${p + n}`, got === want, `ได้ ${JSON.stringify(r)} · คาด ${want === 'ok' ? 'รับ' : want}`));
  }
  expect(res.every(Boolean)).toBe(true);
});

test('TC-G9-7 วันตามเวลา Asia/Bangkok · g9OkRate ที่ค่าขอบ G10 @UNIT', async ({ page }) => {
  const c = await consolePage(page, 'TC-G9-7 · bangkokDate · g9OkRate · hw/app/web/lib/rules.mjs');
  const { bangkokDate, g9OkRate } = await rules();
  const res = [];
  res.push(await c.check('bangkokDate(2026-12-20T16:59:59.999Z) = 2026-12-20', bangkokDate('2026-12-20T16:59:59.999Z') === '2026-12-20', bangkokDate('2026-12-20T16:59:59.999Z')));
  res.push(await c.check('bangkokDate(2026-12-20T17:00:00.000Z) = 2026-12-21', bangkokDate('2026-12-20T17:00:00.000Z') === '2026-12-21', bangkokDate('2026-12-20T17:00:00.000Z')));
  for (const [ok, warn, alert, want] of [[51, 22, 0, '69.9'], [7, 3, 0, '70.0'], [47, 20, 0, '70.1'], [0, 0, 0, 'NA']]) {
    const t = g9OkRate(ok, warn, alert).text;
    res.push(await c.check(`g9OkRate(${ok}, ${warn}, ${alert}) = ${want}`, t === want, t));
  }
  expect(res.every(Boolean)).toBe(true);
});

test('TC-AI-1 ตารางแปลงคลาส (train.py class-map) @SCR', async ({ page }) => {
  const c = await consolePage(page, 'TC-AI-1 · python3 hw/app/ai/train/train.py class-map');
  const out = fs.mkdtempSync(path.join(os.tmpdir(), 'ai1-'));
  await c.log('$ python3 hw/app/ai/train/train.py class-map --results <tmp> --ignore-phase   # tmp: do not write into hw/results', 'cmd');
  const r = run('python3', [path.join(AI, 'train/train.py'), 'class-map', '--results', out, '--ignore-phase'], REPO);
  await c.log(r.out.trim());
  const m = JSON.parse(fs.readFileSync(path.join(out, 'train/class-map.json'), 'utf8'));
  await c.log(JSON.stringify(m));
  const inv = { car: [], bus: [], truck: [] };
  for (const [cat, cls] of Object.entries(m.category_to_class)) inv[m.classes[String(cls)]].push(Number(cat));
  for (const k in inv) inv[k].sort((a, b) => a - b);
  const all = Object.keys(m.category_to_class).map(Number);
  const res = [
    await c.check('car ← 5', JSON.stringify(inv.car) === '[5]', JSON.stringify(inv.car)),
    await c.check('bus ← 1 3 4 7', JSON.stringify(inv.bus) === '[1,3,4,7]', JSON.stringify(inv.bus)),
    await c.check('truck ← 2 6 8 9 10 11 12', JSON.stringify(inv.truck) === '[2,6,8,9,10,11,12]', JSON.stringify(inv.truck)),
    await c.check('ครบ 12 เลขไม่ซ้ำ', all.length === 12 && new Set(all).size === 12),
    await c.check('เลขคลาสตอนเทรน car 0 · bus 1 · truck 2', m.classes['0'] === 'car' && m.classes['1'] === 'bus' && m.classes['2'] === 'truck'),
  ];
  expect(res.every(Boolean)).toBe(true);
});

test('TC-AI-2 สคริปต์เทรนไม่ใช้ split test (selftest · smoke stub) @SCR', async ({ page }) => {
  test.setTimeout(300000);
  const c = await consolePage(page, 'TC-AI-2 · train.py selftest · smoke --engine stub (CPU)');
  await c.log('$ python3 hw/app/ai/train/train.py selftest', 'cmd');
  const s1 = runAll('python3', [path.join(AI, 'train/train.py'), 'selftest'], REPO);
  for (const l of tail(s1.out, 3)) await c.log(l, '', 60);
  await c.log('$ python3 hw/app/ai/train/train.py smoke --engine stub', 'cmd');
  const s2 = runAll('python3', [path.join(AI, 'train/train.py'), 'smoke', '--engine', 'stub'], REPO);
  for (const l of tail(s2.out, 6)) await c.log(l, '', 60);
  const src = fs.readFileSync(path.join(AI, 'train/train.py'), 'utf8');
  const splits = (src.match(/HF_SPLITS\s*=\s*\{[^}]*\}/) || [''])[0];
  await c.log(`allowed HF splits: ${splits}`);
  // code that would touch hidden_eval/ (open/glob/listdir/Path on a hidden path); docstrings that only mention it do not count
  const hiddenRead = /(open|glob|listdir|iterdir|Path|scandir)\([^)\n]*hidden/.test(src);
  const counts = (src.match(/EXPECTED_COUNTS\s*=\s*\{[^}]*\}/) || [''])[0];
  await c.log(`expected counts: ${counts}`);
  const res = [
    await c.check('selftest จบด้วยรหัส 0', s1.code === 0),
    await c.check('smoke จบด้วยรหัส 0', s2.code === 0),
    await c.check('โหลดเฉพาะ train และ validation (ไม่มี test)', /"train"\s*:\s*"train"/.test(splits) && /"validation"\s*:\s*"val"/.test(splits) && !/"test"\s*:/.test(splits)),
    await c.check('มีตัวกัน split test (_guard_split)', /def _guard_split/.test(src)),
    await c.check('จำนวน train 2,634 · validation 458', /"train":\s*2634/.test(counts) && /"val":\s*458/.test(counts), counts),
    await c.check('ไม่มีการอ่าน hidden_eval/', !hiddenRead),
  ];
  expect(res.every(Boolean)).toBe(true);
});

test('TC-AI-3 ตัวชี้วัดคำนวณตรงตัวอย่างโจทย์ §6 @SCR', async ({ page }) => {
  const c = await consolePage(page, 'TC-AI-3 · hw/app/ai/eval/metrics.py · ตัวอย่าง 4 ภาพของ PROBLEM §6');
  const py = `import json,sys\nsys.path.insert(0,'.')\nimport metrics as m\nT=[{"car":12,"bus":1,"truck":2},{"car":20,"bus":0,"truck":1},{"car":3,"bus":1,"truck":8},{"car":5,"bus":0,"truck":0}]\nA=[{"car":13,"bus":1,"truck":2},{"car":18,"bus":0,"truck":1},{"car":3,"bus":1,"truck":7},{"car":5,"bus":0,"truck":0}]\nr={"sa":m.status_agreement(A,T),"car":m.wape(A,T,"car"),"bus":m.wape(A,T,"bus"),"truck":m.wape(A,T,"truck")}\nA2=A+[None];T2=T+[{"car":2,"bus":1,"truck":0}]\nr["null_sa"]=m.status_agreement(A2,T2);r["null_car"]=m.wape(A2,T2,"car");r["null_bus"]=m.wape(A2,T2,"bus")\nprint(json.dumps(r))`;
  await c.log('$ python3 -c "import metrics; ..."  (cwd hw/app/ai/eval)', 'cmd');
  const r = run('python3', ['-c', py], path.join(AI, 'eval'));
  await c.log(r.out.trim());
  const v = JSON.parse(r.out.trim().split('\n').pop());
  // 5th line answer=null, truth (2,1,0): agreement 2/5 = 40.0 · wape_car (3+2)/42 = 11.9 · wape_bus 1/3 = 33.3
  const res = [
    await c.check('status_agreement = 50.0', v.sa === 50.0, String(v.sa)),
    await c.check('wape_car = 7.5', v.car === 7.5, String(v.car)),
    await c.check('wape_bus = 0.0', v.bus === 0.0, String(v.bus)),
    await c.check('wape_truck = 9.1', v.truck === 9.1, String(v.truck)),
    await c.check('answer = null นับเป็นสถานะไม่ตรง (2/5 = 40.0)', v.null_sa === 40.0, String(v.null_sa)),
    await c.check('answer = null ใช้ 0 ทุกคลาสใน WAPE (car 5/42 = 11.9 · bus 1/3 = 33.3)', v.null_car === 11.9 && v.null_bus === 33.3, `${v.null_car} · ${v.null_bus}`),
  ];
  expect(res.every(Boolean)).toBe(true);
});

test('TC-AI-4 สัญญา POST /predict ของ serve (engine ทดสอบ · CPU) @SCR', async ({ page }) => {
  const c = await consolePage(page, 'TC-AI-4 · hw/app/ai/serve/test_serve.py (B10) + ตรวจสัญญาจากซอร์ส');
  await c.log('$ cd hw/app/ai/serve && python3 -m unittest test_serve -v', 'cmd');
  const r = runAll('python3', ['-m', 'unittest', 'test_serve', '-v'], path.join(AI, 'serve'));
  for (const l of tail(r.out, 9)) await c.log(l, '', 60);
  const src = fs.readFileSync(path.join(AI, 'serve/serve.py'), 'utf8');
  const res = [
    await c.check('unittest ผ่าน (serialization · batch · authentication · settings)', r.code === 0 && /\nOK/.test(r.out)),
    await c.check('มี test_authentication (ไม่มี Bearer → 401)', /def test_authentication/.test(fs.readFileSync(path.join(AI, 'serve/test_serve.py'), 'utf8')) && /401/.test(src)),
    await c.check('ตอบ tag · model · raw{boxes, conf_threshold, imgsz}', /["']tag["']/.test(src) && /["']model["']/.test(src) && /["']boxes["']/.test(src) && /conf_threshold/.test(src) && /imgsz/.test(src)),
    await c.check('cls ∈ car bus truck', /car/.test(src) && /bus/.test(src) && /truck/.test(src)),
  ];
  expect(res.every(Boolean)).toBe(true);
});

test('TC-AI-5 เกณฑ์ผ่านของ loadgen ที่ค่าขอบ (p95 500/501 · error 0.9/1.0%) @SCR', async ({ page }) => {
  const c = await consolePage(page, 'TC-AI-5 · hw/app/ai/loadgen summarize กับ loadgen_raw สังเคราะห์');
  const py = String.raw`
import json,sys,datetime as dt
sys.path.insert(0,'.')
import loadgen
base=dt.datetime(2026,12,21,5,0,0,tzinfo=dt.timezone.utc)
iso=lambda t: t.isoformat(timespec='milliseconds').replace('+00:00','Z')
def rows(lat_ms, errors=0, n_req=None):
    out=[]; n_req=n_req or len(lat_ms)
    for i in range(n_req):
        s=base+dt.timedelta(seconds=10+i*59.0/n_req)
        lat=lat_ms[i % len(lat_ms)]
        bad=i<errors
        out.append({"tag":"hw-12a-xxxxxx","request_id":"r%d"%i,"x_upstream":"127.0.0.1:8101","status":500 if bad else 200,"error":None,
          "config":"c1","n":1,"run":1,"user":0,"item_id":"x","level_start":iso(base),"t_start":iso(s),"t_first":iso(s),"t_end":iso(s+dt.timedelta(milliseconds=lat))})
    return out
def lvl(r): return loadgen.summarize(r)["c1"]["levels"][0]
A=[100]*94+[500]+[900]*5
B=[100]*94+[501]+[900]*5
res={"a":lvl(rows(A)),"b":lvl(rows(B)),"c":lvl(rows([100],errors=9,n_req=1000)),"d":lvl(rows([100],errors=10,n_req=1000))}
print(json.dumps(res))`;
  await c.log('$ python3 - <<EOF  (import loadgen; summarize(rows))  cwd hw/app/ai/loadgen', 'cmd');
  const r = run('python3', ['-c', py], path.join(AI, 'loadgen'));
  const v = JSON.parse(r.out.trim().split('\n').pop());
  for (const k of ['a', 'b', 'c', 'd']) await c.log(`(${k}) requests ${v[k].requests} · p95_ms ${v[k].p95_ms} · error_rate_pct ${v[k].error_rate_pct} · pass ${v[k].pass}`);
  const res = [
    await c.check('(ก) 100 คำขอ p95 = 500 ms → ผ่าน', v.a.requests === 100 && v.a.pass === true, `p95 ${v.a.p95_ms}`),
    await c.check('(ข) p95 = 501 ms → ไม่ผ่าน', v.b.pass === false, `p95 ${v.b.p95_ms}`),
    await c.check('(ค) 1,000 คำขอ error 9 (0.9%) → ผ่าน', v.c.requests === 1000 && v.c.pass === true, `${v.c.error_rate_pct}%`),
    await c.check('(ง) error 10 (1.0%) → ไม่ผ่าน', v.d.pass === false, `${v.d.error_rate_pct}%`),
  ];
  expect(res.every(Boolean)).toBe(true);
});

test('TC-SEC-2 ไม่มีความลับใน repository @SYS', async ({ page }) => {
  const c = await consolePage(page, 'TC-SEC-2 · ไฟล์ที่จะถูก track (git ls-files -co --exclude-standard) · หา .env และรูปแบบความลับ');
  const list = sh('git', ['ls-files', '-co', '--exclude-standard'], { cwd: REPO }).trim().split('\n').filter(Boolean);
  await c.log(`$ git ls-files -co --exclude-standard   → ${list.length} files (repo has no commit yet; this is what \`git add -A\` would track)`, 'cmd');
  const envFiles = list.filter(f => /(^|\/)\.env(\.|$)/.test(f) && !f.endsWith('.env.example'));
  const pats = [['Bearer [A-Za-z0-9]{16,}', /Bearer [A-Za-z0-9]{16,}/], ['sk-', /sk-/], ['hf_', /hf_/], ['password=', /password=/]];
  const hits = [];
  for (const f of list) {
    const p = path.join(REPO, f);
    let s; try { s = fs.readFileSync(p); } catch { continue; }
    if (s.includes(0)) continue; // binary
    const text = s.toString('utf8');
    text.split('\n').forEach((line, i) => { for (const [n, re] of pats) if (re.test(line)) hits.push(`${f}:${i + 1} [${n}]`); });
  }
  await c.log(`.env files tracked: ${envFiles.length}`);
  // supplementary (does not change the verdict of the plan's literal grep): token-shaped values only
  const real = [/sk-[A-Za-z0-9_-]{20,}/, /hf_[A-Za-z0-9]{30,}/, /Bearer [A-Za-z0-9]{16,}/, /ghp_[A-Za-z0-9]{30,}/];
  const tokenHits = [];
  for (const f of list) {
    let text; try { text = fs.readFileSync(path.join(REPO, f), 'utf8'); } catch { continue; }
    if (text.includes('\0')) continue;
    text.split('\n').forEach((line, i) => { if (real.some(re => re.test(line))) tokenHits.push(`${f}:${i + 1}`); });
  }
  const storage = list.filter(f => /storage-?state/i.test(f));
  await c.log(`supplementary: token-shaped values ${tokenHits.length} · storage-state files ${storage.length}`, 'dim');
  for (const h of hits.slice(0, 14)) await c.log(h, 'bad', 80);
  const r1 = await c.check('ไม่มี .env (ยกเว้น .env.example)', envFiles.length === 0, envFiles.join(' '));
  const r2 = await c.check('literal grep ตามแผน = 0 รายการ', hits.length === 0, `${hits.length} รายการ (อาจเป็น false positive)`);
  await c.check('รูปแบบ token ที่ตรวจพบ', tokenHits.length === 0, `${tokenHits.length} รายการ`);
  fs.mkdirSync(path.join(REPO, 'hw/test/evidence/sys'), { recursive: true });
  fs.writeFileSync(path.join(REPO, 'hw/test/evidence/sys/TC-SEC-2.txt'), [`files=${list.length}`, `env_files=${envFiles.join(',')}`, `token_shaped=${tokenHits.length}`, `storage_state_files=${storage.length}`, `literal_grep_hits=${hits.length}`, ...hits].join('\n') + '\n');
  expect(envFiles).toEqual([]);
  expect(hits).toEqual([]);
});
