# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: 02-unit.spec.mjs >> TC-SEC-2 ไม่มีความลับใน repository @SYS
- Location: tests/02-unit.spec.mjs:216:1

# Error details

```
Error: expect(received).toEqual(expected) // deep equality

- Expected  -   1
+ Received  + 160

- Array []
+ Array [
+   "hw/app/ai/train/train.py:423 [hf_]",
+   "hw/app/ai/train/train.py:424 [hf_]",
+   "hw/app/ai/train/train.py:425 [hf_]",
+   "hw/app/ai/train/train.py:428 [hf_]",
+   "hw/app/ai/train/train.py:446 [hf_]",
+   "hw/app/ai/train/train.py:490 [hf_]",
+   "hw/app/ai/train/train.py:492 [hf_]",
+   "hw/app/ai/train/train.py:497 [hf_]",
+   "hw/app/ai/train/train.py:539 [hf_]",
+   "hw/app/ai/train/train.py:540 [hf_]",
+   "hw/app/ai/train/train.py:543 [hf_]",
+   "hw/app/ai/train/train.py:545 [hf_]",
+   "hw/app/ai/train/train.py:546 [hf_]",
+   "hw/app/ai/train/train.py:563 [hf_]",
+   "hw/app/ai/train/train.py:564 [hf_]",
+   "hw/app/web/server.mjs:74 [password=]",
+   "hw/test/TEST-PLAN.md:262 [sk-]",
+   "hw/test/TEST-PLAN.md:262 [hf_]",
+   "hw/test/TEST-PLAN.md:262 [password=]",
+   "hw/test/e2e/tests/02-unit.spec.mjs:221 [sk-]",
+   "hw/test/e2e/tests/02-unit.spec.mjs:221 [hf_]",
+   "hw/test/e2e/tests/02-unit.spec.mjs:221 [password=]",
+   "hw/test/e2e/tests/02-unit.spec.mjs:232 [sk-]",
+   "hw/test/e2e/tests/02-unit.spec.mjs:232 [hf_]",
+   "hw/test/evidence/round-a/unit-results.json:452 [sk-]",
+   "hw/test/evidence/round-a/unit-results.json:452 [hf_]",
+   "hw/test/evidence/round-a/unit-results.json:452 [password=]",
+   "hw/test/evidence/round-a/unit-results.json:453 [sk-]",
+   "hw/test/evidence/round-a/unit-results.json:453 [hf_]",
+   "hw/test/evidence/round-a/unit-results.json:453 [password=]",
+   "hw/test/evidence/round-a/unit-results.json:468 [sk-]",
+   "hw/test/evidence/round-a/unit-results.json:468 [hf_]",
+   "hw/test/evidence/round-a/unit-results.json:468 [password=]",
+   "hw/test/evidence/round3/results.json:172 [sk-]",
+   "hw/test/evidence/round3/results.json:172 [hf_]",
+   "hw/test/evidence/round3/results.json:172 [password=]",
+   "hw/test/evidence/round3/results.json:173 [sk-]",
+   "hw/test/evidence/round3/results.json:173 [hf_]",
+   "hw/test/evidence/round3/results.json:173 [password=]",
+   "hw/test/evidence/round3/results.json:188 [sk-]",
+   "hw/test/evidence/round3/results.json:188 [hf_]",
+   "hw/test/evidence/round3/results.json:188 [password=]",
+   "hw/test/evidence/round3/videos/TC-SEC-2.json:1 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:6 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:7 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:8 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:9 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:10 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:11 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:12 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:13 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:14 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:15 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:16 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:17 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:18 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:19 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:20 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:21 [password=]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:22 [sk-]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:23 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:24 [password=]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:25 [sk-]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:26 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:27 [password=]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:28 [sk-]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:29 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:30 [sk-]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:31 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:32 [password=]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:33 [sk-]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:34 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:35 [password=]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:36 [sk-]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:37 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:38 [password=]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:39 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:40 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:41 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:42 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:43 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:44 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:45 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:46 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:47 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:48 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:49 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:50 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:51 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:52 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:53 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:54 [password=]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:55 [sk-]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:56 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:57 [password=]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:58 [sk-]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:59 [sk-]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:60 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:61 [sk-]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:62 [password=]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:63 [sk-]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:64 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:65 [sk-]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:66 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:67 [sk-]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:68 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:69 [password=]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:70 [sk-]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:71 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:72 [password=]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:73 [sk-]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:74 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:75 [password=]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:76 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:77 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:78 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:79 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:80 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:81 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:82 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:83 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:84 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:85 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:86 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:87 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:88 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:89 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:90 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:91 [password=]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:92 [sk-]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:93 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:94 [password=]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:95 [sk-]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:96 [sk-]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:97 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:98 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:99 [sk-]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:100 [password=]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:101 [password=]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:102 [sk-]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:103 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:104 [sk-]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:105 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:106 [sk-]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:107 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:108 [password=]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:109 [sk-]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:110 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:111 [sk-]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:112 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:113 [sk-]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:114 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:115 [password=]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:116 [sk-]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:117 [password=]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:118 [hf_]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:119 [password=]",
+   "hw/test/evidence/sys/TC-SEC-2.txt:120 [password=]",
+ ]
```

# Page snapshot

```yaml
- generic [active] [ref=e1]:
  - heading "TC-SEC-2 · ไฟล์ที่จะถูก track (git ls-files -co --exclude-standard) · หา .env และรูปแบบความลับ" [level=1] [ref=e2]
  - generic [ref=e3]:
    - generic [ref=e4]: "$ git ls-files -co --exclude-standard → 667 files (repo has no commit yet; this is what `git add -A` would track)"
    - generic [ref=e5]: ".env files tracked: 0"
    - generic [ref=e6]: "supplementary: token-shaped values 0 · storage-state files 0"
    - generic [ref=e7]: hw/app/ai/train/train.py:423 [hf_]
    - generic [ref=e8]: hw/app/ai/train/train.py:424 [hf_]
    - generic [ref=e9]: hw/app/ai/train/train.py:425 [hf_]
    - generic [ref=e10]: hw/app/ai/train/train.py:428 [hf_]
    - generic [ref=e11]: hw/app/ai/train/train.py:446 [hf_]
    - generic [ref=e12]: hw/app/ai/train/train.py:490 [hf_]
    - generic [ref=e13]: hw/app/ai/train/train.py:492 [hf_]
    - generic [ref=e14]: hw/app/ai/train/train.py:497 [hf_]
    - generic [ref=e15]: hw/app/ai/train/train.py:539 [hf_]
    - generic [ref=e16]: hw/app/ai/train/train.py:540 [hf_]
    - generic [ref=e17]: hw/app/ai/train/train.py:543 [hf_]
    - generic [ref=e18]: hw/app/ai/train/train.py:545 [hf_]
    - generic [ref=e19]: hw/app/ai/train/train.py:546 [hf_]
    - generic [ref=e20]: hw/app/ai/train/train.py:563 [hf_]
    - generic [ref=e21]: PASS ไม่มี .env (ยกเว้น .env.example)
    - generic [ref=e22]: FAIL literal grep ตามแผน = 0 รายการ · 158 รายการ (อาจเป็น false positive)
    - generic [ref=e23]: PASS รูปแบบ token ที่ตรวจพบ · 0 รายการ
```

# Test source

```ts
  148 |   const c = await consolePage(page, 'TC-AI-3 · hw/app/ai/eval/metrics.py · ตัวอย่าง 4 ภาพของ PROBLEM §6');
  149 |   const py = `import json,sys\nsys.path.insert(0,'.')\nimport metrics as m\nT=[{"car":12,"bus":1,"truck":2},{"car":20,"bus":0,"truck":1},{"car":3,"bus":1,"truck":8},{"car":5,"bus":0,"truck":0}]\nA=[{"car":13,"bus":1,"truck":2},{"car":18,"bus":0,"truck":1},{"car":3,"bus":1,"truck":7},{"car":5,"bus":0,"truck":0}]\nr={"sa":m.status_agreement(A,T),"car":m.wape(A,T,"car"),"bus":m.wape(A,T,"bus"),"truck":m.wape(A,T,"truck")}\nA2=A+[None];T2=T+[{"car":2,"bus":1,"truck":0}]\nr["null_sa"]=m.status_agreement(A2,T2);r["null_car"]=m.wape(A2,T2,"car");r["null_bus"]=m.wape(A2,T2,"bus")\nprint(json.dumps(r))`;
  150 |   await c.log('$ python3 -c "import metrics; ..."  (cwd hw/app/ai/eval)', 'cmd');
  151 |   const r = run('python3', ['-c', py], path.join(AI, 'eval'));
  152 |   await c.log(r.out.trim());
  153 |   const v = JSON.parse(r.out.trim().split('\n').pop());
  154 |   // 5th line answer=null, truth (2,1,0): agreement 2/5 = 40.0 · wape_car (3+2)/42 = 11.9 · wape_bus 1/3 = 33.3
  155 |   const res = [
  156 |     await c.check('status_agreement = 50.0', v.sa === 50.0, String(v.sa)),
  157 |     await c.check('wape_car = 7.5', v.car === 7.5, String(v.car)),
  158 |     await c.check('wape_bus = 0.0', v.bus === 0.0, String(v.bus)),
  159 |     await c.check('wape_truck = 9.1', v.truck === 9.1, String(v.truck)),
  160 |     await c.check('answer = null นับเป็นสถานะไม่ตรง (2/5 = 40.0)', v.null_sa === 40.0, String(v.null_sa)),
  161 |     await c.check('answer = null ใช้ 0 ทุกคลาสใน WAPE (car 5/42 = 11.9 · bus 1/3 = 33.3)', v.null_car === 11.9 && v.null_bus === 33.3, `${v.null_car} · ${v.null_bus}`),
  162 |   ];
  163 |   expect(res.every(Boolean)).toBe(true);
  164 | });
  165 | 
  166 | test('TC-AI-4 สัญญา POST /predict ของ serve (engine ทดสอบ · CPU) @SCR', async ({ page }) => {
  167 |   const c = await consolePage(page, 'TC-AI-4 · hw/app/ai/serve/test_serve.py (B10) + ตรวจสัญญาจากซอร์ส');
  168 |   await c.log('$ cd hw/app/ai/serve && python3 -m unittest test_serve -v', 'cmd');
  169 |   const r = runAll('python3', ['-m', 'unittest', 'test_serve', '-v'], path.join(AI, 'serve'));
  170 |   for (const l of tail(r.out, 9)) await c.log(l, '', 60);
  171 |   const src = fs.readFileSync(path.join(AI, 'serve/serve.py'), 'utf8');
  172 |   const res = [
  173 |     await c.check('unittest ผ่าน (serialization · batch · authentication · settings)', r.code === 0 && /\nOK/.test(r.out)),
  174 |     await c.check('มี test_authentication (ไม่มี Bearer → 401)', /def test_authentication/.test(fs.readFileSync(path.join(AI, 'serve/test_serve.py'), 'utf8')) && /401/.test(src)),
  175 |     await c.check('ตอบ tag · model · raw{boxes, conf_threshold, imgsz}', /["']tag["']/.test(src) && /["']model["']/.test(src) && /["']boxes["']/.test(src) && /conf_threshold/.test(src) && /imgsz/.test(src)),
  176 |     await c.check('cls ∈ car bus truck', /car/.test(src) && /bus/.test(src) && /truck/.test(src)),
  177 |   ];
  178 |   expect(res.every(Boolean)).toBe(true);
  179 | });
  180 | 
  181 | test('TC-AI-5 เกณฑ์ผ่านของ loadgen ที่ค่าขอบ (p95 500/501 · error 0.9/1.0%) @SCR', async ({ page }) => {
  182 |   const c = await consolePage(page, 'TC-AI-5 · hw/app/ai/loadgen summarize กับ loadgen_raw สังเคราะห์');
  183 |   const py = String.raw`
  184 | import json,sys,datetime as dt
  185 | sys.path.insert(0,'.')
  186 | import loadgen
  187 | base=dt.datetime(2026,12,21,5,0,0,tzinfo=dt.timezone.utc)
  188 | iso=lambda t: t.isoformat(timespec='milliseconds').replace('+00:00','Z')
  189 | def rows(lat_ms, errors=0, n_req=None):
  190 |     out=[]; n_req=n_req or len(lat_ms)
  191 |     for i in range(n_req):
  192 |         s=base+dt.timedelta(seconds=10+i*59.0/n_req)
  193 |         lat=lat_ms[i % len(lat_ms)]
  194 |         bad=i<errors
  195 |         out.append({"tag":"hw-12a-xxxxxx","request_id":"r%d"%i,"x_upstream":"127.0.0.1:8101","status":500 if bad else 200,"error":None,
  196 |           "config":"c1","n":1,"run":1,"user":0,"item_id":"x","level_start":iso(base),"t_start":iso(s),"t_first":iso(s),"t_end":iso(s+dt.timedelta(milliseconds=lat))})
  197 |     return out
  198 | def lvl(r): return loadgen.summarize(r)["c1"]["levels"][0]
  199 | A=[100]*94+[500]+[900]*5
  200 | B=[100]*94+[501]+[900]*5
  201 | res={"a":lvl(rows(A)),"b":lvl(rows(B)),"c":lvl(rows([100],errors=9,n_req=1000)),"d":lvl(rows([100],errors=10,n_req=1000))}
  202 | print(json.dumps(res))`;
  203 |   await c.log('$ python3 - <<EOF  (import loadgen; summarize(rows))  cwd hw/app/ai/loadgen', 'cmd');
  204 |   const r = run('python3', ['-c', py], path.join(AI, 'loadgen'));
  205 |   const v = JSON.parse(r.out.trim().split('\n').pop());
  206 |   for (const k of ['a', 'b', 'c', 'd']) await c.log(`(${k}) requests ${v[k].requests} · p95_ms ${v[k].p95_ms} · error_rate_pct ${v[k].error_rate_pct} · pass ${v[k].pass}`);
  207 |   const res = [
  208 |     await c.check('(ก) 100 คำขอ p95 = 500 ms → ผ่าน', v.a.requests === 100 && v.a.pass === true, `p95 ${v.a.p95_ms}`),
  209 |     await c.check('(ข) p95 = 501 ms → ไม่ผ่าน', v.b.pass === false, `p95 ${v.b.p95_ms}`),
  210 |     await c.check('(ค) 1,000 คำขอ error 9 (0.9%) → ผ่าน', v.c.requests === 1000 && v.c.pass === true, `${v.c.error_rate_pct}%`),
  211 |     await c.check('(ง) error 10 (1.0%) → ไม่ผ่าน', v.d.pass === false, `${v.d.error_rate_pct}%`),
  212 |   ];
  213 |   expect(res.every(Boolean)).toBe(true);
  214 | });
  215 | 
  216 | test('TC-SEC-2 ไม่มีความลับใน repository @SYS', async ({ page }) => {
  217 |   const c = await consolePage(page, 'TC-SEC-2 · ไฟล์ที่จะถูก track (git ls-files -co --exclude-standard) · หา .env และรูปแบบความลับ');
  218 |   const list = sh('git', ['ls-files', '-co', '--exclude-standard'], { cwd: REPO }).trim().split('\n').filter(Boolean);
  219 |   await c.log(`$ git ls-files -co --exclude-standard   → ${list.length} files (repo has no commit yet; this is what \`git add -A\` would track)`, 'cmd');
  220 |   const envFiles = list.filter(f => /(^|\/)\.env(\.|$)/.test(f) && !f.endsWith('.env.example'));
  221 |   const pats = [['Bearer [A-Za-z0-9]{16,}', /Bearer [A-Za-z0-9]{16,}/], ['sk-', /sk-/], ['hf_', /hf_/], ['password=', /password=/]];
  222 |   const hits = [];
  223 |   for (const f of list) {
  224 |     const p = path.join(REPO, f);
  225 |     let s; try { s = fs.readFileSync(p); } catch { continue; }
  226 |     if (s.includes(0)) continue; // binary
  227 |     const text = s.toString('utf8');
  228 |     text.split('\n').forEach((line, i) => { for (const [n, re] of pats) if (re.test(line)) hits.push(`${f}:${i + 1} [${n}]`); });
  229 |   }
  230 |   await c.log(`.env files tracked: ${envFiles.length}`);
  231 |   // supplementary (does not change the verdict of the plan's literal grep): token-shaped values only
  232 |   const real = [/sk-[A-Za-z0-9_-]{20,}/, /hf_[A-Za-z0-9]{30,}/, /Bearer [A-Za-z0-9]{16,}/, /ghp_[A-Za-z0-9]{30,}/];
  233 |   const tokenHits = [];
  234 |   for (const f of list) {
  235 |     let text; try { text = fs.readFileSync(path.join(REPO, f), 'utf8'); } catch { continue; }
  236 |     if (text.includes('\0')) continue;
  237 |     text.split('\n').forEach((line, i) => { if (real.some(re => re.test(line))) tokenHits.push(`${f}:${i + 1}`); });
  238 |   }
  239 |   const storage = list.filter(f => /storage-?state/i.test(f));
  240 |   await c.log(`supplementary: token-shaped values ${tokenHits.length} · storage-state files ${storage.length}`, 'dim');
  241 |   for (const h of hits.slice(0, 14)) await c.log(h, 'bad', 80);
  242 |   const r1 = await c.check('ไม่มี .env (ยกเว้น .env.example)', envFiles.length === 0, envFiles.join(' '));
  243 |   const r2 = await c.check('literal grep ตามแผน = 0 รายการ', hits.length === 0, `${hits.length} รายการ (อาจเป็น false positive)`);
  244 |   await c.check('รูปแบบ token ที่ตรวจพบ', tokenHits.length === 0, `${tokenHits.length} รายการ`);
  245 |   fs.mkdirSync(path.join(REPO, 'hw/test/evidence/sys'), { recursive: true });
  246 |   fs.writeFileSync(path.join(REPO, 'hw/test/evidence/sys/TC-SEC-2.txt'), [`files=${list.length}`, `env_files=${envFiles.join(',')}`, `token_shaped=${tokenHits.length}`, `storage_state_files=${storage.length}`, `literal_grep_hits=${hits.length}`, ...hits].join('\n') + '\n');
  247 |   expect(envFiles).toEqual([]);
> 248 |   expect(hits).toEqual([]);
      |                ^ Error: expect(received).toEqual(expected) // deep equality
  249 | });
  250 | 
```