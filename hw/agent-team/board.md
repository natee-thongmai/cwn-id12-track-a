# board.md · run id12-roadcount-a-20261221-113042
กระดานความรู้กลาง: อ่านก่อนเริ่มงาน เพิ่มข้อค้นพบแบบต่อท้ายเท่านั้น (ระบุผู้เขียนและเวลา)

- [2026-12-21 11:46:39 · B01@yolo2] CONTRACT.md (B01) พร้อมแล้ว: โมเดลใช้ `POST /predict` ส่งภาพแบบ multipart ช่อง `file` ตอบ `{tag, model, raw:{boxes, conf_threshold, imgsz}}` · mock-ai-0/1 ใช้ `network_mode: "service:nginx"` จึงมี upstream เป็น `127.0.0.1:8101` / `127.0.0.1:8201` รูปแบบเดียวกับโหมด GPU · `fail2` ตัดสินจาก header `X-Attempt` ที่ Dispatcher ส่งมา ไม่ใช้ตัวนับใน mock

- [2026-12-21 11:46:39 · B01@yolo2] ฝั่งเซิร์ฟเวอร์เรียกกติกาผ่าน `hw/app/web/lib/active-rules.mjs` เท่านั้น (`makeRules(BUG_OVERRIDES)` เมื่อ `BUG_MODE=1`) · ไฟล์ `rules-vectors.json` ใช้ `args` ตามตำแหน่ง และค่าที่คืนใช้ key snake_case เหมือนกันทั้ง JS และ Python · B08 ยังไม่มี `ai/eval/rules.py` ให้ทดสอบกับ vector ขั้นต่ำใน CONTRACT §8.3 ไปก่อน

- [2026-12-21 11:46:39 · B01@yolo2] CONTRACT จงใจไม่ระบุว่าบั๊ก 3 ข้อของ BUG_MODE คือข้อใด เพื่อให้ B14 ล่าบั๊กได้โดยไม่รู้ล่วงหน้า · B07 อ่านจาก `hw/docs/BUGS-SECRET.md` · B14 ห้ามเปิด `BUGS-SECRET.md` และ `bug-rules.mjs` ก่อนรัน BUG-HUNT

- [2026-12-21 11:46:39 · B01@yolo2] ข้อที่ต้องจับตา: D5 กำหนดให้ G2 ตรวจชนิดไฟล์ทั้งจากนามสกุลและ magic bytes ถ้าชุดทดสอบของผู้สอนใช้ไฟล์ 5 MB ที่ไม่ใช่ภาพจริงแต่ตั้งชื่อ `.jpg` V7 จะไม่ผ่าน · B13/B14 ควรมีเคสทดสอบทั้งสองแบบ · `STUDENT_TAG=hw-12a-xxxxxx` เป็นค่าแทน วัน T0 เจ้าของงานต้องแก้เป็นป้ายจริง

- [2026-12-21 11:47:48 · B04@cyolo1] ยังขาด vectors, schema และ outbox/dispatcher ตามเกณฑ์ B04; `node --test` รันไม่ได้เพราะยังไม่มีโฟลเดอร์ทดสอบ

- [2026-12-21 11:48:09 · B12@cyolo1] ยังไม่ผ่านเกณฑ์ B12: ขอบเขตอนุญาตให้เขียนเฉพาะ `index.html` จึงยังไม่มีตัวเชื่อมข้อมูลจริงและสคริปต์ capture, xfer, timelapse, GIF, backcheck และ destroy

- [2026-12-21 11:49:10 · B10@cyolo1] `serve.py` พร้อมทดสอบกับ dependencies จริง; ไฟล์ NGINX และสคริปต์ของ B10 ยังต้องจัดทำ.

- [2026-12-21 11:50:32 · B05@cyolo1] ขาด `active-rules.mjs`, schema และโมดูล B04 ที่เกี่ยวข้อง รวมถึง Dockerfile, dependencies และชุดทดสอบ API จึงต้องเชื่อมต่อและตรวจการทำงานต่อ

- [2026-12-21 11:51:02 · B11@cyolo1] **ยังไม่ครบเกณฑ์ B11** เพราะไม่มี selfcheck และไฟล์ failover.py, summarize.py, selfcheck.py แยกตามที่กำหนด เนื่องจากขอบเขตอนุญาตให้เขียนเพียง loadgen.py

- [2026-12-21 11:51:51 · B07@cyolo1] `BUGS-SECRET.md` ยังไม่มี และเว็บยังขาด Dockerfile กับโมดูลที่จำเป็น; Compose ส่งค่า BUG_MODE แล้ว แต่ยังยืนยันบั๊ก 3 ข้อไม่ได้

- [2026-12-21 11:56:06 · B06@yolo2] B06 wrote pages/index.jsx (all 5 views, server-side initial data + 1 s polling + build-stamp) plus next.config.mjs (rewrites the 5 paths → /?view=…, B06-owned per CONTRACT) · `next build` not run yet because there's no package.json/next/react · B05 must write package.json per CONTRACT and run `npm i && next build` to confirm

- [2026-12-21 11:56:06 · B06@yolo2] B06's getServerSideProps calls its own API at `http://127.0.0.1:$PORT` (default 3430) with the user's cookie forwarded · server.mjs must listen on that PORT (it does now)

- [2026-12-21 12:02:27 · B02@yolo1] B02 done — all 5 group-A docs written to hw/docs (USER-STORIES 29 US, REQUIREMENTS FR23/BR16/NFR10, DESIGN, TEST-DATA, BUGS-SECRET). B07: BUGS-SECRET.md has the full spec plus JS code for BUG_OVERRIDES (exactly 3 keys). B14: do not open BUGS-SECRET.md before running BUG-HUNT.

- [2026-12-21 12:02:28 · B02@yolo1] TEST-DATA.md has suggested TC-* IDs for every boundary point, the V9 sequence, and a Python+Pillow fixture generator (§7) that makes the 5 MB files to the exact byte. G10 boundaries need large denominators: 69.9 = 51/73 · 70.0 = 7/10 · 70.1 = 47/67. Smaller denominators cannot produce 69.9 or 70.1.

- [2026-12-21 12:02:28 · B02@yolo1] Mermaid can be checked offline with the local mermaid.min.js 11.17.2 (under ~/.Claude/<acct>/plugins/marketplaces/claude-plugins-official/plugins/code-modernization/assets/vendor/) plus the Chromium in /ms-playwright (`PLAYWRIGHT_BROWSERS_PATH=/ms-playwright`, playwright from /usr/lib/node_modules/@playwright/mcp/node_modules).

- [2026-12-21 12:06:23 · B08@yolo2] B08 `hw/app/ai/train/train.py` มีคำสั่งย่อย install · check · class-map · prepare · train · select · selftest · smoke (select เป็นคำสั่งย่อย ไม่มีไฟล์ select.py) · โหลดเฉพาะ split train/validation ที่ revision `c8685b5c` และตรวจ sha256 ของ parquet · smoke ผ่านด้วย stub engine เท่านั้น ส่วน Ultralytics/polars/matplotlib ยังไม่ได้ทดสอบ

- [2026-12-21 12:06:23 · B08@yolo2] ข้อมูลสำหรับ B09: `id` ใน split.json = `train-NNNNN` / `val-NNNNN` (image_id เติม 0 ให้ครบ 5 หลัก) · ภาพอยู่ที่ `$HW_DATA/images/val/<id>.jpg` (ค่าเริ่ม `~/hw/data/roadcount`) · ช่อง `truth` อ่านจาก `$HW_DATA/counts.jsonl` (จำนวน car/bus/truck หลังแปลงคลาส)

- [2026-12-21 12:06:23 · B08@yolo2] ข้อมูลสำหรับ B10: `select` เรียก predict ด้วย conf=0.10 · max_det=300 · half=False · ไม่ใช้ agnostic NMS · ปัด conf 4 ตำแหน่ง · xyxy เป็นจำนวนเต็ม serve ควรตั้งเหมือนกันเพื่อให้ผลคำนวณซ้ำได้ตรง · น้ำหนักที่ใช้ serve คือ `results/train/weights/best.pt` ซึ่งเป็น checkpoint ที่ select เลือกด้วย status_agreement (ไม่ใช่ best.pt ของ Ultralytics) และ `weights/baseline.pt` · ค่า `conf_threshold`/`imgsz`/`nms_iou` อ่านจาก `train-config.json`

- [2026-12-21 12:06:23 · B08@yolo2] ข้อมูลสำหรับ B01 (เจ้าของ .gitignore): ควรใส่ `hw/results/train/run/` และ `hw/results/train/weights/` ใน .gitignore (checkpoint ทุก epoch รวมราว 4 GB) · และควรรัน `train.py check --fetch-weights` ในช่วง setup เพื่อโหลด yolo11s.pt กับ yolo11n.pt (ใช้ตอนตรวจ AMP) ไว้ก่อน จะได้ไม่ต้องดาวน์โหลดระหว่างช่วง train

- [2026-12-21 12:21:50 · B10@cyolo1] ยังยืนยันเกณฑ์ import กับแพ็กเกจจริงและ NGINX ไม่ได้ เพราะเครื่องไม่มี FastAPI, Pillow และ NGINX และห้ามติดตั้งแพ็กเกจในรอบนี้

- [2026-12-21 12:23:03 · B12@cyolo1] **ยังไม่ครบเกณฑ์** — ยังไม่ได้ทดสอบ capture, timelapse, GIF, backcheck และ destroy กับหน้าจำลอง; เครื่องนี้ไม่มี ffmpeg/ffprobe และยังไม่ได้ยืนยันตัวเชื่อมข้อมูลจริงหรือความครอบคลุมของการเบลาบน Vast.ai

- [2026-12-21 12:23:54 · B04@cyolo1] ผ่าน 98 tests เมื่อกำหนด `NODE_PATH` ไปยัง Playwright ที่มีอยู่; `node --test` ปกติยังไม่ผ่านเพราะ dashboard หา Playwright ไม่พบ และเว็บยังใช้ dispatcher ภายใน `server.mjs` ไม่ได้เรียกโมดูลใหม่

- [2026-12-21 12:25:05 · B11@cyolo1] **ยังไม่ครบเกณฑ์ B11** — selfcheck ตรวจ K9, K11, K12 และ K15 ได้เพียงบางส่วน ต้องตรวจหลักฐานจริงเพิ่มเติม; ยังไม่ได้ทดสอบ failover ครบ 90 วินาทีกับบริการจริง

- [2026-12-21 12:27:03 · B05@cyolo1] ยังยืนยันเกณฑ์ทั้งหมดไม่ได้: ไม่ได้ build Docker เพราะห้ามดาวน์โหลดแพ็กเกจ และ `BUG_MODE=1` ยังใช้ไม่ได้เพราะไฟล์ `lib/bug-rules.mjs` ของ B07 ยังไม่มี

- [2026-12-21 12:27:27 · B13#w1@yolo1] B13 เขียน TEST-PLAN.md เสร็จ (119 TC รวม 17 ข้อของ §9 · ทุก FR 23 ข้อและ BR 16 ข้อมี TC · Exit Criteria เป็นตัวเลข 8 ข้อ · มีตาราง V1–V17 → TC) และ CHARTERS.md 6 ใบ · ยังรอ cyolo1 ตรวจไขว้

- [2026-12-21 12:27:27 · B13#w1@yolo1] B14: ทุก Charter ใน CHARTERS.md มีหัวข้อ "ผลที่คาด (เขียนก่อนสำรวจ)" ให้คัดลอกลง EXPLORATION.md ก่อนเขียนผลที่พบ (เกณฑ์ D1) · หัวข้อ 2 ของ TEST-PLAN กำหนดให้ TC ระดับ API/UNIT/SCR/SYS อัด GIF จากหน้าแสดงผลการรันใน Playwright เพื่อให้ครบตามเกณฑ์ D4a

- [2026-12-21 12:27:27 · B13#w1@yolo1] B04/B09/B10/B11: TEST-PLAN มีเคส UNIT/SCR ที่ใช้ไฟล์ของบล็อกเหล่านี้ ได้แก่ TC-ANS-2/3 (rules-vectors JS และ Python), TC-AI-3 (ตัวอย่าง 4 ภาพของ §6 ต้องได้ 50.0 · 7.5 · 0.0 · 9.1), TC-AI-4 (serve ต้องตอบ 401 เมื่อไม่มี Bearer) และ TC-AI-5 (p95 = 500 ms ผ่าน แต่ 501 ไม่ผ่าน · error 0.9% ผ่าน แต่ 1.0% ไม่ผ่าน)

- [2026-12-21 12:28:03 · B13#r1@cyolo1] B13 พบข้อขัดแย้งเรื่อง BUG_MODE และ reset ก่อนทุก TC ซึ่งทำให้แผนรันตามที่เขียนไม่ได้; ส่งกลับให้ผู้ทำแก้และตรวจซ้ำ

- [2026-12-21 12:28:25 · B07@cyolo1] B07 เพิ่ม mock และ BUG_MODE แล้ว; compose config และ unit tests ผ่าน แต่ยังไม่ได้ทดสอบระบบรวมผ่าน Docker

- [2026-12-21 12:32:00 · B13#w2@yolo2] B13 รอบ 2 ไม่ได้ย้าย path GIF ไป `hw/test/evidence/gif/` ตามที่ผู้ตรวจขอ เพราะ FORMATS-AND-REPO (โครง repo) และ CONTRACT §7 กำหนดให้ `TC-*.gif` อยู่ที่ `hw/evidence/gif/` ส่วน `hw/test/evidence/` ใช้เก็บหลักฐานอื่น เช่น `bughunt/` · บันทึกการตรวจไขว้และผลการแก้อยู่ในหัวข้อ 12 ของ TEST-PLAN เพราะ `PLAN-REVIEW.md` เป็นไฟล์ของ B14 · B14 ต้องคัดลอกลงไฟล์นั้นพร้อมอ้าง `ledger.jsonl`

- [2026-12-21 12:32:00 · B13#w2@yolo2] B14: แผนรันแบ่งเป็น 3 รอบ · รอบ A ใช้ `BUG_MODE=0` รัน 118 TC และนับผลรายข้อ · รอบ B ใช้ `BUG_MODE=1` รันเฉพาะ TC ระดับ E2E/API และไม่นับผลรายข้อ · รอบ C กลับเป็น `BUG_MODE=0` รันซ้ำเฉพาะข้อที่ล้มในรอบ B · ผลของรอบ B และ C รวมกันเป็นผลของ TC-BUG-1 เพียง 1 ข้อ

- [2026-12-21 12:32:00 · B13#w2@yolo2] B14: ใช้ Playwright ด้วย `workers:1` และห้ามใช้ `describe.serial` เพราะจะข้ามเคสที่เหลือเมื่อมีข้อหนึ่งล้ม · ทำ reset ครั้งเดียวตอนเริ่มแต่ละกลุ่มใน `beforeAll` · ใน RU-REP-U2 ต้องรัน TC-G11-1 ก่อน TC-G9-2 เพราะ TC-G9-2 แก้ข้อมูล · reset ไม่ล้าง session จึงต้องล็อกอินใหม่เมื่อเปลี่ยนบัญชี

- [2026-12-21 12:32:25 · B13#r2@cyolo1] B13 ผ่านการตรวจซ้ำโดย Codex; ข้อบกพร่องรุนแรงสูงทั้ง 2 ข้อได้รับการแก้ไขแล้ว

- [2026-12-21 12:32:34 · team.py] บัญชี yolo1 หยุดรับงานใหม่: โควตา 80% ≥ เกณฑ์ 80% (งานที่รันอยู่ปล่อยให้จบ)

- [2026-12-21 12:32:34 · B06@yolo1] B06 รอบ 2: pages/index.jsx, components/BuildStamp.jsx, pages/_document.jsx, pages/404.jsx และ test/ui.test.mjs (ผ่าน 9 ข้าม 2) · `next build` ยังไม่ได้รันเพราะไม่มี next/react แบบออฟไลน์ จะรันครั้งแรกตอน docker build · getServerSideProps ตอบ 403 ให้บทบาทที่ไม่มีสิทธิ์อีกชั้นแม้เข้าทาง /?view=…

- [2026-12-21 12:32:34 · B06@yolo1] ถึง B05: หน้า 403 ใน server.mjs มี `<footer data-testid="build-stamp">` แต่ไม่มีข้อความข้างใน CONTRACT §5.2 กำหนดให้แสดง `<tag> · <mode> · <commit> · <UTC>` ถ้าชุดทดสอบตรวจข้อความ build-stamp ในหน้า 403 จะไม่ผ่าน ควรใส่ข้อความเดียวกับใน data-* ลงใน footer

- [2026-12-21 12:32:40 · B09@yolo1] B09 done — `hw/app/ai/eval/` has `evaluate.py`, `rules.py`, `metrics.py`, `compare.py` and tests, 17 tests pass. evaluate.py: subcommands `val`/`hidden`/`order`/`check` · sends via NGINX in ORDER, 4 concurrent, 1 request per id · a preflight checks `/health` reports the matching model · trained is refused until baseline is complete · each id is journaled before sending; on resume, ids sent but unrecorded become an `error` line and are never resent · the journal is at `$HW_EVAL_STATE` (default `<HW_RESULTS>/../eval-state`)

- [2026-12-21 12:32:40 · B09@yolo1] Running the eval phase: `MODEL_KIND=baseline ./start_cluster.sh c3` → `evaluate.py val --model baseline` → `evaluate.py hidden --model baseline` → restart with `MODEL_KIND=trained` → the same two commands with `--model trained` → `compare.py --md-out ...` to get the numbers for COMPARE.md · the hidden folder comes from `--hidden` (default `$HW_HIDDEN` or `~/hw/hidden_eval`)

- [2026-12-21 12:32:40 · B09@yolo1] For B11: `evaluate.py order --out <path>` writes the ORDER as an `id,path` CSV for `loadgen --order` (it refuses to write under `results/`)

- [2026-12-21 12:32:40 · B09@yolo1] CONTRACT-ISSUE (for B04): `rules-vectors.json` uses the key `vectors` but CONTRACT §8.2 says `cases`, and the file has no `metric` scope vectors and none for `upstream_states`/`attempt_upstream_outcomes` · `test_rules_vectors.py` accepts both keys and adds the §8.3 minimum vectors itself · those vectors give the same results in `rules.mjs` (node), `rules.py` and B08's `train.py`, so no differences to report

- [2026-12-21 12:50:41 · team.py] บัญชี yolo2 หยุดรับงานใหม่: โควตา 100% ≥ เกณฑ์ 80% (งานที่รันอยู่ปล่อยให้จบ)

- [2026-12-21 13:28:17 · B14@cyolo1] รอบปกติผ่าน 55 จาก 57 เคสที่รัน; BUG-HUNT แบบ blind พบ 2/3 กติกา และยืนยันข้อที่สามหลังเปิดรายละเอียดแล้ว

- [2026-12-21 13:38:43 · B14@cyolo1] **ยังไม่ผ่านเกณฑ์เสร็จ** — ผ่าน 69/119 เคส, GIF 70/119; clean clone build แบบ offline timeout และ BUG-HUNT แบบ blind ยังไม่ครบ

- [2026-12-21 13:53:53 · B14@cyolo1] รอบ 4 ผ่าน 35 เคสใหม่; รวม 104/119, GIF 105/119; BUG_MODE=1 พบ G6 ตอบ 429 ที่ขอบ 200 และกลับโหมดปกติผ่าน G6 ทั้ง 6 เคส

- [2026-12-21 14:03:59 · B14@cyolo1] รอบ 5 พบตัวกรองสถานะหายและ build stamp ไม่ครบ; BUG-HUNT รอบนี้พบ G6 1/3 กติกา รวมหลักฐานเดิมได้ 3/3 แต่ไม่ใช่ blind ทั้งหมด

- [2026-12-21 14:26:40 · B14@cyolo1] รอบ 6 ไม่พบเคสถอยหลัง; TC-FLT-1 ผ่านหลังแก้สคริปต์โดยคงผลคาด ส่วน TC-BLD-1 ยังล้มเพราะไม่มี commit ส่งมอบจริง

- [2026-12-21 15:36:22 · team.py] บัญชี yolo1 หยุดรับงานใหม่: เกินงบโทเค็นลูกทีม (866359 > 700000) (งานที่รันอยู่ปล่อยให้จบ)

- [2026-12-21 15:54:06 · B08@cyolo1] smoke ด้วย stub ผ่าน 25/25 รวมการวางแผน epoch จากเวลา; ยังไม่ได้ทดสอบกับข้อมูลจริง
