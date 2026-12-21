# คำสั่งและบริบทงาน

โจทย์: สร้าง RoadCount ข้อ 1 แทร็ก A เลขผู้สอบ 12 ตาม brief และ TEAM-RULES โดยไม่ใช้ GPU หรือชุดวัดผลลับระหว่างพัฒนา

งานทีม run `id12-roadcount-a-20261221-113042`: แยก B01–B14; ผลและบัญชีผู้ทำอ้างอิง ledger ของ run นั้น แผนทดสอบ B13 เขียนโดย Claude yolo1 แก้โดย Claude yolo2 และตรวจโดย Codex cyolo1; B14 รอบแรก Claude yolo2 หยุดเพราะ session limit รอบต่อมา Codex cyolo1 ตรวจผลที่มีและทำต่อ โปรดดู TEST-REPORT สำหรับสิ่งที่รันและข้อจำกัดจริง

---
## ภาคผนวก: พรอมต์รอบแก้ (rework) ที่ส่งเพิ่มใน run เดียวกัน

พรอมต์รอบแรกของทุกบล็อกอยู่ใน hw/plan/graph-export.json (ส่งออกจาก dag-planner) พรอมต์ต่อไปนี้คือส่วนที่ผู้ควบคุมเพิ่มเมื่อรันซ้ำบล็อกเดิมด้วย team.py run --resume ... --set <บล็อก>.prompt=...

# พรอมต์รอบแก้ (รอบ 2)

## B04
เป้าหมายรวมของโปรเจกต์: RoadCount ข้อ 1 (แทร็ก A) เลขผู้สอบ 12: เว็บ Next.js+PostgreSQL+docker compose (พอร์ต 3430) + สคริปต์เทรน/ประเมิน/serve/loadgen ของ YOLO11s + เอกสาร + ชุดทดสอบ ตามโครง repo ใน /workspace/final-hw/brief-a/FORMATS-AND-REPO.md ก่อนเริ่มทุกบล็อกให้อ่าน /workspace/final-hw/brief-a/TEAM-RULES.md, /workspace/final-hw/HANDOFF.md และไฟล์ brief-a ที่เกี่ยวกับบล็อกตัวเอง (PROBLEM.md, RUBRIC.md, WEB-SPEC.md, EVIDENCE-AND-SERVING.md, FORMATS-AND-REPO.md, TRAINING-RECIPE.md) path ผลทั้งหมดอยู่ใต้รากของ repo (= cwd) เช่น hw/docs/... ห้ามเห็นหรือใช้ชุดวัดผลลับ ห้ามแสดงความลับ ห้าม push ห้ามใช้ GPU
คุณรับผิดชอบบล็อก B04 (1 ใน 14 บล็อก): กติกา R1-R4/G1-G12 + DB schema + Outbox + Dispatcher
รายละเอียดงาน: คิดสถานะที่เว็บเท่านั้น ฝั่ง GPU ส่งเฉพาะ raw อย่าเดาเกณฑ์ ใช้ตารางค่าขอบใน PROBLEM.md เทียบเป็นจำนวนเต็ม ตรวจ R4 จากภาพจริงเสมอ (ด้านสั้น<320) แม้ในโหมดจำลอง
ไฟล์ผลที่ต้องเขียน: /workspace/plans/id12-roadcount-a/app/hw/app/web/lib/rules.mjs (โฟลเดอร์ทำงานร่วมของทีม = /workspace/plans/id12-roadcount-a/app)
เกณฑ์เสร็จ (ต้องตรวจได้): rules.mjs (ฟังก์ชันล้วน R1-R4 G1-G12 ตาม PROBLEM.md) + hw/test/vectors/rules-vectors.json (ค่าขอบทุกจุดทั้ง 3 ด้านของ R1-R4 และ G1-G12) + hw/app/web/db/schema.sql + outbox/dispatcher module (G4 ด่วนไม่เกิน 4 ติดกัน, G5 ลองซ้ำ 3 ครั้ง, SKIP LOCKED) และ node --test ผ่านทั้งหมดโดยไม่ใช้ DB จริง
ไฟล์ของบล็อกก่อนหน้าที่ต้องอ่านก่อนเริ่ม (อ่านเองจากไฟล์ ไม่ต้องให้ใครส่งเนื้อหามา):
- /workspace/plans/id12-roadcount-a/app/hw/docs/CONTRACT.md (ผลของ B01: โครง hw/ + สัญญากลาง CONTRACT.md)
ห้ามแก้หรือลบไฟล์ที่เป็นของบล็อกอื่น แต่ **เขียนได้หลายไฟล์** ตามที่เกณฑ์เสร็จของบล็อกนี้ระบุทุกข้อ (สร้างไฟล์ที่ขาดทั้งหมดใต้ hw/ ตามโครงใน CONTRACT.md)
ห้ามทำงานนอกโฟลเดอร์ app/ ของแผนนี้
เมื่อเสร็จ ตอบสั้น ๆ 1–2 บรรทัดว่าเขียนไฟล์อะไร (path) และผ่านเกณฑ์เสร็จหรือไม่

[รอบแก้ — รอบที่ 2] รอบแรกเขียนได้ไฟล์เดียวจึงไม่ครบเกณฑ์เสร็จ ไฟล์จากรอบแรกมีอยู่แล้ว ให้อ่านแล้วต่อเติมให้ครบทุกข้อของเกณฑ์เสร็จ อย่าเขียนทับส่วนที่ถูกต้อง ห้ามติดตั้งแพ็กเกจจากอินเทอร์เน็ต (เขียน package.json/Dockerfile/requirements ให้ติดตั้งตอน docker build จริง) ใช้ node:test และไลบรารีมาตรฐานสำหรับทดสอบ ถ้าบางข้อยังทำไม่ได้ ให้ระบุให้ชัดในคำตอบท้ายสุด ว่าข้อไหนและเพราะอะไร

## B05
เป้าหมายรวมของโปรเจกต์: RoadCount ข้อ 1 (แทร็ก A) เลขผู้สอบ 12: เว็บ Next.js+PostgreSQL+docker compose (พอร์ต 3430) + สคริปต์เทรน/ประเมิน/serve/loadgen ของ YOLO11s + เอกสาร + ชุดทดสอบ ตามโครง repo ใน /workspace/final-hw/brief-a/FORMATS-AND-REPO.md ก่อนเริ่มทุกบล็อกให้อ่าน /workspace/final-hw/brief-a/TEAM-RULES.md, /workspace/final-hw/HANDOFF.md และไฟล์ brief-a ที่เกี่ยวกับบล็อกตัวเอง (PROBLEM.md, RUBRIC.md, WEB-SPEC.md, EVIDENCE-AND-SERVING.md, FORMATS-AND-REPO.md, TRAINING-RECIPE.md) path ผลทั้งหมดอยู่ใต้รากของ repo (= cwd) เช่น hw/docs/... ห้ามเห็นหรือใช้ชุดวัดผลลับ ห้ามแสดงความลับ ห้าม push ห้ามใช้ GPU
คุณรับผิดชอบบล็อก B05 (1 ใน 14 บล็อก): เว็บ API: auth · สิทธิ์ · ส่งชุด · ผล · แก้ผล · รายงาน · telemetry · test API · health
รายละเอียดงาน: อ่าน hw/docs/CONTRACT.md และโมดูลของ B04 เท่านั้น ห้ามแก้ไฟล์ B04 หน้าเว็บ UI เป็นของ B06 ให้ B05 เปิด route ที่ UI ต้องใช้ตาม CONTRACT
ไฟล์ผลที่ต้องเขียน: /workspace/plans/id12-roadcount-a/app/hw/app/web/server.mjs (โฟลเดอร์ทำงานร่วมของทีม = /workspace/plans/id12-roadcount-a/app)
เกณฑ์เสร็จ (ต้องตรวจได้): server.mjs + Dockerfile ของ web: /api/health={status:ok} · ล็อกอิน 4 บัญชี (รหัสผ่าน Hw-test-pass) · G1-G3 G6(429+Retry-After) G8 G9 G11 G12 · /api/test/reset และ /api/test/dispatcher (ต้องมี X-Test-Key) · data-seq/data-attempts · /telemetry ข้อมูล upstream (data-state up/down ตามนิยาม) · build-stamp data · บริการรันได้ด้วย node โดยไม่มี GPU และ node --test ของ API ผ่าน
ไฟล์ของบล็อกก่อนหน้าที่ต้องอ่านก่อนเริ่ม (อ่านเองจากไฟล์ ไม่ต้องให้ใครส่งเนื้อหามา):
- /workspace/plans/id12-roadcount-a/app/hw/app/web/lib/rules.mjs (ผลของ B04: กติกา R1-R4/G1-G12 + DB schema + Outbox + Dispatcher)
ห้ามแก้หรือลบไฟล์ที่เป็นของบล็อกอื่น แต่ **เขียนได้หลายไฟล์** ตามที่เกณฑ์เสร็จของบล็อกนี้ระบุทุกข้อ (สร้างไฟล์ที่ขาดทั้งหมดใต้ hw/ ตามโครงใน CONTRACT.md)
ห้ามทำงานนอกโฟลเดอร์ app/ ของแผนนี้
เมื่อเสร็จ ตอบสั้น ๆ 1–2 บรรทัดว่าเขียนไฟล์อะไร (path) และผ่านเกณฑ์เสร็จหรือไม่

[รอบแก้ — รอบที่ 2] รอบแรกเขียนได้ไฟล์เดียวจึงไม่ครบเกณฑ์เสร็จ ไฟล์จากรอบแรกมีอยู่แล้ว ให้อ่านแล้วต่อเติมให้ครบทุกข้อของเกณฑ์เสร็จ อย่าเขียนทับส่วนที่ถูกต้อง ห้ามติดตั้งแพ็กเกจจากอินเทอร์เน็ต (เขียน package.json/Dockerfile/requirements ให้ติดตั้งตอน docker build จริง) ใช้ node:test และไลบรารีมาตรฐานสำหรับทดสอบ ถ้าบางข้อยังทำไม่ได้ ให้ระบุให้ชัดในคำตอบท้ายสุด ว่าข้อไหนและเพราะอะไร

## B06
เป้าหมายรวมของโปรเจกต์: RoadCount ข้อ 1 (แทร็ก A) เลขผู้สอบ 12: เว็บ Next.js+PostgreSQL+docker compose (พอร์ต 3430) + สคริปต์เทรน/ประเมิน/serve/loadgen ของ YOLO11s + เอกสาร + ชุดทดสอบ ตามโครง repo ใน /workspace/final-hw/brief-a/FORMATS-AND-REPO.md ก่อนเริ่มทุกบล็อกให้อ่าน /workspace/final-hw/brief-a/TEAM-RULES.md, /workspace/final-hw/HANDOFF.md และไฟล์ brief-a ที่เกี่ยวกับบล็อกตัวเอง (PROBLEM.md, RUBRIC.md, WEB-SPEC.md, EVIDENCE-AND-SERVING.md, FORMATS-AND-REPO.md, TRAINING-RECIPE.md) path ผลทั้งหมดอยู่ใต้รากของ repo (= cwd) เช่น hw/docs/... ห้ามเห็นหรือใช้ชุดวัดผลลับ ห้ามแสดงความลับ ห้าม push ห้ามใช้ GPU
คุณรับผิดชอบบล็อก B06 (1 ใน 14 บล็อก): UI Next.js ทุกหน้า + data-testid + build-stamp
ไฟล์ผลที่ต้องเขียน: /workspace/plans/id12-roadcount-a/app/hw/app/web/pages/index.jsx (โฟลเดอร์ทำงานร่วมของทีม = /workspace/plans/id12-roadcount-a/app)
เกณฑ์เสร็จ (ต้องตรวจได้): หน้า /login /submit /results /report /telemetry ภาษาไทย มี data-testid และ data-* ครบตามตารางใน WEB-SPEC.md ทุกแถว · build-stamp ท้ายทุกหน้า · /results ไม่แบ่งหน้า ≥300 แถว · ผู้ไม่มีสิทธิ์ถูกพากลับ /login หรือ 403 · next build ผ่าน
ไฟล์ของบล็อกก่อนหน้าที่ต้องอ่านก่อนเริ่ม (อ่านเองจากไฟล์ ไม่ต้องให้ใครส่งเนื้อหามา):
- /workspace/plans/id12-roadcount-a/app/hw/app/web/server.mjs (ผลของ B05: เว็บ API: auth · สิทธิ์ · ส่งชุด · ผล · แก้ผล · รายงาน · telemetry · test API · health)
- /workspace/plans/id12-roadcount-a/app/hw/app/web/public/roadcount-logo.png (ผลของ B03: ภาพประกอบเว็บ: โลโก้ + ภาพสถานะว่าง)
ห้ามแก้หรือลบไฟล์ที่เป็นของบล็อกอื่น แต่ **เขียนได้หลายไฟล์** ตามที่เกณฑ์เสร็จของบล็อกนี้ระบุทุกข้อ (สร้างไฟล์ที่ขาดทั้งหมดใต้ hw/ ตามโครงใน CONTRACT.md)
ห้ามทำงานนอกโฟลเดอร์ app/ ของแผนนี้
เมื่อเสร็จ ตอบสั้น ๆ 1–2 บรรทัดว่าเขียนไฟล์อะไร (path) และผ่านเกณฑ์เสร็จหรือไม่

[รอบแก้ — รอบที่ 2] รอบแรกเขียนได้ไฟล์เดียวจึงไม่ครบเกณฑ์เสร็จ ไฟล์จากรอบแรกมีอยู่แล้ว ให้อ่านแล้วต่อเติมให้ครบทุกข้อของเกณฑ์เสร็จ อย่าเขียนทับส่วนที่ถูกต้อง ห้ามติดตั้งแพ็กเกจจากอินเทอร์เน็ต (เขียน package.json/Dockerfile/requirements ให้ติดตั้งตอน docker build จริง) ใช้ node:test และไลบรารีมาตรฐานสำหรับทดสอบ ถ้าบางข้อยังทำไม่ได้ ให้ระบุให้ชัดในคำตอบท้ายสุด ว่าข้อไหนและเพราะอะไร และเมื่อ B05 สร้าง package.json แล้ว ให้ตรวจ next build ได้ถ้ามี dependencies ในเครื่อง ไม่มีก็ให้ระบุ

## B07
เป้าหมายรวมของโปรเจกต์: RoadCount ข้อ 1 (แทร็ก A) เลขผู้สอบ 12: เว็บ Next.js+PostgreSQL+docker compose (พอร์ต 3430) + สคริปต์เทรน/ประเมิน/serve/loadgen ของ YOLO11s + เอกสาร + ชุดทดสอบ ตามโครง repo ใน /workspace/final-hw/brief-a/FORMATS-AND-REPO.md ก่อนเริ่มทุกบล็อกให้อ่าน /workspace/final-hw/brief-a/TEAM-RULES.md, /workspace/final-hw/HANDOFF.md และไฟล์ brief-a ที่เกี่ยวกับบล็อกตัวเอง (PROBLEM.md, RUBRIC.md, WEB-SPEC.md, EVIDENCE-AND-SERVING.md, FORMATS-AND-REPO.md, TRAINING-RECIPE.md) path ผลทั้งหมดอยู่ใต้รากของ repo (= cwd) เช่น hw/docs/... ห้ามเห็นหรือใช้ชุดวัดผลลับ ห้ามแสดงความลับ ห้าม push ห้ามใช้ GPU
คุณรับผิดชอบบล็อก B07 (1 ใน 14 บล็อก): docker compose + NGINX (จำลอง) + mock-ai + BUG_MODE
รายละเอียดงาน: ยังไม่ต้อง build จริงถ้าไม่มี docker ในที่รัน แต่ต้องตรวจ yaml/สคริปต์ด้วยเครื่องมือที่มี อ่านชุดข้อมูลบั๊กจาก hw/docs/BUGS-SECRET.md (B02) ถ้ายังไม่มีไฟล์ให้ใช้ ID กติกาจาก CONTRACT
ไฟล์ผลที่ต้องเขียน: /workspace/plans/id12-roadcount-a/app/hw/app/docker-compose.yml (โฟลเดอร์ทำงานร่วมของทีม = /workspace/plans/id12-roadcount-a/app)
เกณฑ์เสร็จ (ต้องตรวจได้): docker-compose.yml ชื่อ service web db nginx mock-ai-0 mock-ai-1 · nginx least_conn + failover + log_format hw เขียนที่ hw/app/logs/nginx_access.log · mock-ai ตอบตามชื่อไฟล์ (poison=500, fail2=500 สองครั้งแรก, MOCK_DELAY_MS) · BUG_MODE=1 ทำกติกาผิด 3 ข้อตาม BUGS-SECRET.md · .env.example ตาม CONTRACT · docker compose config ผ่าน
ไฟล์ของบล็อกก่อนหน้าที่ต้องอ่านก่อนเริ่ม (อ่านเองจากไฟล์ ไม่ต้องให้ใครส่งเนื้อหามา):
- /workspace/plans/id12-roadcount-a/app/hw/app/web/server.mjs (ผลของ B05: เว็บ API: auth · สิทธิ์ · ส่งชุด · ผล · แก้ผล · รายงาน · telemetry · test API · health)
ห้ามแก้หรือลบไฟล์ที่เป็นของบล็อกอื่น แต่ **เขียนได้หลายไฟล์** ตามที่เกณฑ์เสร็จของบล็อกนี้ระบุทุกข้อ (สร้างไฟล์ที่ขาดทั้งหมดใต้ hw/ ตามโครงใน CONTRACT.md)
ห้ามทำงานนอกโฟลเดอร์ app/ ของแผนนี้
เมื่อเสร็จ ตอบสั้น ๆ 1–2 บรรทัดว่าเขียนไฟล์อะไร (path) และผ่านเกณฑ์เสร็จหรือไม่

[รอบแก้ — รอบที่ 2] รอบแรกเขียนได้ไฟล์เดียวจึงไม่ครบเกณฑ์เสร็จ ไฟล์จากรอบแรกมีอยู่แล้ว ให้อ่านแล้วต่อเติมให้ครบทุกข้อของเกณฑ์เสร็จ อย่าเขียนทับส่วนที่ถูกต้อง ห้ามติดตั้งแพ็กเกจจากอินเทอร์เน็ต (เขียน package.json/Dockerfile/requirements ให้ติดตั้งตอน docker build จริง) ใช้ node:test และไลบรารีมาตรฐานสำหรับทดสอบ ถ้าบางข้อยังทำไม่ได้ ให้ระบุให้ชัดในคำตอบท้ายสุด ว่าข้อไหนและเพราะอะไร

## B10
เป้าหมายรวมของโปรเจกต์: RoadCount ข้อ 1 (แทร็ก A) เลขผู้สอบ 12: เว็บ Next.js+PostgreSQL+docker compose (พอร์ต 3430) + สคริปต์เทรน/ประเมิน/serve/loadgen ของ YOLO11s + เอกสาร + ชุดทดสอบ ตามโครง repo ใน /workspace/final-hw/brief-a/FORMATS-AND-REPO.md ก่อนเริ่มทุกบล็อกให้อ่าน /workspace/final-hw/brief-a/TEAM-RULES.md, /workspace/final-hw/HANDOFF.md และไฟล์ brief-a ที่เกี่ยวกับบล็อกตัวเอง (PROBLEM.md, RUBRIC.md, WEB-SPEC.md, EVIDENCE-AND-SERVING.md, FORMATS-AND-REPO.md, TRAINING-RECIPE.md) path ผลทั้งหมดอยู่ใต้รากของ repo (= cwd) เช่น hw/docs/... ห้ามเห็นหรือใช้ชุดวัดผลลับ ห้ามแสดงความลับ ห้าม push ห้ามใช้ GPU
คุณรับผิดชอบบล็อก B10 (1 ใน 14 บล็อก): serve บนเครื่องเช่า: FastAPI micro-batch + NGINX GPU + setup
ไฟล์ผลที่ต้องเขียน: /workspace/plans/id12-roadcount-a/app/hw/app/ai/serve/serve.py (โฟลเดอร์ทำงานร่วมของทีม = /workspace/plans/id12-roadcount-a/app)
เกณฑ์เสร็จ (ต้องตรวจได้): serve.py (FastAPI + micro-batching ต่อ process, 4 process ต่อ GPU พอร์ต 8101-8104/8201-8204, CUDA_VISIBLE_DEVICES ตามกลุ่ม, สลับน้ำหนัก baseline↔trained, ตอบ raw.boxes ทุกกรอบ conf>=0.10 + conf_threshold + imgsz, ตรวจ Bearer key) · nginx_gpu.conf (least_conn, proxy_next_upstream error timeout non_idempotent, client_max_body_size 32m, log_format hw, ไม่มีคีย์จริง ใช้ include ไฟล์แยก) · start_cluster.sh/stop script (LF) · setup_rented.sh (ตรวจ torch True 2, ติดตั้ง libgl1 libglib2.0-0 nginx) · ทดสอบ import และ unit test บน CPU ผ่าน
ไฟล์ของบล็อกก่อนหน้าที่ต้องอ่านก่อนเริ่ม (อ่านเองจากไฟล์ ไม่ต้องให้ใครส่งเนื้อหามา):
- /workspace/plans/id12-roadcount-a/app/hw/docs/CONTRACT.md (ผลของ B01: โครง hw/ + สัญญากลาง CONTRACT.md)
ห้ามแก้หรือลบไฟล์ที่เป็นของบล็อกอื่น แต่ **เขียนได้หลายไฟล์** ตามที่เกณฑ์เสร็จของบล็อกนี้ระบุทุกข้อ (สร้างไฟล์ที่ขาดทั้งหมดใต้ hw/ ตามโครงใน CONTRACT.md)
ห้ามทำงานนอกโฟลเดอร์ app/ ของแผนนี้
เมื่อเสร็จ ตอบสั้น ๆ 1–2 บรรทัดว่าเขียนไฟล์อะไร (path) และผ่านเกณฑ์เสร็จหรือไม่

[รอบแก้ — รอบที่ 2] รอบแรกเขียนได้ไฟล์เดียวจึงไม่ครบเกณฑ์เสร็จ ไฟล์จากรอบแรกมีอยู่แล้ว ให้อ่านแล้วต่อเติมให้ครบทุกข้อของเกณฑ์เสร็จ อย่าเขียนทับส่วนที่ถูกต้อง ห้ามติดตั้งแพ็กเกจจากอินเทอร์เน็ต (เขียน package.json/Dockerfile/requirements ให้ติดตั้งตอน docker build จริง) ใช้ node:test และไลบรารีมาตรฐานสำหรับทดสอบ ถ้าบางข้อยังทำไม่ได้ ให้ระบุให้ชัดในคำตอบท้ายสุด ว่าข้อไหนและเพราะอะไร

## B11
เป้าหมายรวมของโปรเจกต์: RoadCount ข้อ 1 (แทร็ก A) เลขผู้สอบ 12: เว็บ Next.js+PostgreSQL+docker compose (พอร์ต 3430) + สคริปต์เทรน/ประเมิน/serve/loadgen ของ YOLO11s + เอกสาร + ชุดทดสอบ ตามโครง repo ใน /workspace/final-hw/brief-a/FORMATS-AND-REPO.md ก่อนเริ่มทุกบล็อกให้อ่าน /workspace/final-hw/brief-a/TEAM-RULES.md, /workspace/final-hw/HANDOFF.md และไฟล์ brief-a ที่เกี่ยวกับบล็อกตัวเอง (PROBLEM.md, RUBRIC.md, WEB-SPEC.md, EVIDENCE-AND-SERVING.md, FORMATS-AND-REPO.md, TRAINING-RECIPE.md) path ผลทั้งหมดอยู่ใต้รากของ repo (= cwd) เช่น hw/docs/... ห้ามเห็นหรือใช้ชุดวัดผลลับ ห้ามแสดงความลับ ห้าม push ห้ามใช้ GPU
คุณรับผิดชอบบล็อก B11 (1 ใน 14 บล็อก): loadgen c1/c2/c3 + failover + summary + selfcheck
ไฟล์ผลที่ต้องเขียน: /workspace/plans/id12-roadcount-a/app/hw/app/ai/loadgen/loadgen.py (โฟลเดอร์ทำงานร่วมของทีม = /workspace/plans/id12-roadcount-a/app)
เกณฑ์เสร็จ (ต้องตรวจได้): loadgen.py (closed-loop think time 0, ขั้น N ตามโจทย์, warm-up 10s + วัด 60s, หยุดเมื่อไม่ผ่าน SLO 2 ขั้นติดกัน, บันทึก loadgen_raw.jsonl ตาม schema ทุกคำขอ) · failover.py (N_f=max(1,floor(c3*0.5)), 90s, หยุดกลุ่ม GPU 1 ที่วินาที 30, failover_timeline.json) · summarize.py (นิยามเดียวกับ hw_checker nearest-rank p95, capacity, error) · selfcheck.py ตรวจ K7 K8 K9 K10 K11 K12 K15 + โครง repo + เพดานขนาดไฟล์ · ทดสอบกับ mock ผ่าน
ไฟล์ของบล็อกก่อนหน้าที่ต้องอ่านก่อนเริ่ม (อ่านเองจากไฟล์ ไม่ต้องให้ใครส่งเนื้อหามา):
- /workspace/plans/id12-roadcount-a/app/hw/app/ai/serve/serve.py (ผลของ B10: serve บนเครื่องเช่า: FastAPI micro-batch + NGINX GPU + setup)
ห้ามแก้หรือลบไฟล์ที่เป็นของบล็อกอื่น แต่ **เขียนได้หลายไฟล์** ตามที่เกณฑ์เสร็จของบล็อกนี้ระบุทุกข้อ (สร้างไฟล์ที่ขาดทั้งหมดใต้ hw/ ตามโครงใน CONTRACT.md)
ห้ามทำงานนอกโฟลเดอร์ app/ ของแผนนี้
เมื่อเสร็จ ตอบสั้น ๆ 1–2 บรรทัดว่าเขียนไฟล์อะไร (path) และผ่านเกณฑ์เสร็จหรือไม่

[รอบแก้ — รอบที่ 2] รอบแรกเขียนได้ไฟล์เดียวจึงไม่ครบเกณฑ์เสร็จ ไฟล์จากรอบแรกมีอยู่แล้ว ให้อ่านแล้วต่อเติมให้ครบทุกข้อของเกณฑ์เสร็จ อย่าเขียนทับส่วนที่ถูกต้อง ห้ามติดตั้งแพ็กเกจจากอินเทอร์เน็ต (เขียน package.json/Dockerfile/requirements ให้ติดตั้งตอน docker build จริง) ใช้ node:test และไลบรารีมาตรฐานสำหรับทดสอบ ถ้าบางข้อยังทำไม่ได้ ให้ระบุให้ชัดในคำตอบท้ายสุด ว่าข้อไหนและเพราะอะไร

## B12
เป้าหมายรวมของโปรเจกต์: RoadCount ข้อ 1 (แทร็ก A) เลขผู้สอบ 12: เว็บ Next.js+PostgreSQL+docker compose (พอร์ต 3430) + สคริปต์เทรน/ประเมิน/serve/loadgen ของ YOLO11s + เอกสาร + ชุดทดสอบ ตามโครง repo ใน /workspace/final-hw/brief-a/FORMATS-AND-REPO.md ก่อนเริ่มทุกบล็อกให้อ่าน /workspace/final-hw/brief-a/TEAM-RULES.md, /workspace/final-hw/HANDOFF.md และไฟล์ brief-a ที่เกี่ยวกับบล็อกตัวเอง (PROBLEM.md, RUBRIC.md, WEB-SPEC.md, EVIDENCE-AND-SERVING.md, FORMATS-AND-REPO.md, TRAINING-RECIPE.md) path ผลทั้งหมดอยู่ใต้รากของ repo (= cwd) เช่น hw/docs/... ห้ามเห็นหรือใช้ชุดวัดผลลับ ห้ามแสดงความลับ ห้าม push ห้ามใช้ GPU
คุณรับผิดชอบบล็อก B12 (1 ใน 14 บล็อก): เครื่องมือหลักฐาน: dashboard · capture · blur · xfer · ffmpeg · gif · backcheck
รายละเอียดงาน: ห้ามอ่าน/เก็บ storage state ของ Vast.ai ลงใน repo ให้รับ path จาก env เท่านั้น ใช้ Playwright ที่ติดตั้งใน container แล้ว
ไฟล์ผลที่ต้องเขียน: /workspace/plans/id12-roadcount-a/app/hw/app/dashboard/index.html (โฟลเดอร์ทำงานร่วมของทีม = /workspace/plans/id12-roadcount-a/app)
เกณฑ์เสร็จ (ต้องตรวจได้): dashboard 4 ช่อง 1280x720 (Vast Instances, nvidia-smi 2 GPU, กราฟ loss, ความคืบหน้า eval, มุมจอ UTC/nonce/commit/phase) · capture.cjs จับ JPEG q70 กว้าง 1280 ทุก 20 วินาที เขียน .tmp→ตรวจ decode/ขนาด→rename + ฉีด CSS เบลออีเมล/ยอดเงิน/key + ส่งภาพขึ้นเครื่องเช่าทันที · xfer.py แบ่งก้อน+sha256+resume · mk_timelapse.sh (ffmpeg 1 fps) · gif.cjs 960px 10fps ≤20s ≤3MB พร้อม ffprobe ตรวจ · backcheck.cjs (≤60s เบลอข้อมูลส่วนตัว) · destroy ที่ยืนยันอัตโนมัติ · ทดสอบแต่ละตัวกับหน้าจำลอง ผ่าน
ไฟล์ของบล็อกก่อนหน้าที่ต้องอ่านก่อนเริ่ม (อ่านเองจากไฟล์ ไม่ต้องให้ใครส่งเนื้อหามา):
- /workspace/plans/id12-roadcount-a/app/hw/docs/CONTRACT.md (ผลของ B01: โครง hw/ + สัญญากลาง CONTRACT.md)
ห้ามแก้หรือลบไฟล์ที่เป็นของบล็อกอื่น แต่ **เขียนได้หลายไฟล์** ตามที่เกณฑ์เสร็จของบล็อกนี้ระบุทุกข้อ (สร้างไฟล์ที่ขาดทั้งหมดใต้ hw/ ตามโครงใน CONTRACT.md)
ห้ามทำงานนอกโฟลเดอร์ app/ ของแผนนี้
เมื่อเสร็จ ตอบสั้น ๆ 1–2 บรรทัดว่าเขียนไฟล์อะไร (path) และผ่านเกณฑ์เสร็จหรือไม่

[รอบแก้ — รอบที่ 2] รอบแรกเขียนได้ไฟล์เดียวจึงไม่ครบเกณฑ์เสร็จ ไฟล์จากรอบแรกมีอยู่แล้ว ให้อ่านแล้วต่อเติมให้ครบทุกข้อของเกณฑ์เสร็จ อย่าเขียนทับส่วนที่ถูกต้อง ห้ามติดตั้งแพ็กเกจจากอินเทอร์เน็ต (เขียน package.json/Dockerfile/requirements ให้ติดตั้งตอน docker build จริง) ใช้ node:test และไลบรารีมาตรฐานสำหรับทดสอบ ถ้าบางข้อยังทำไม่ได้ ให้ระบุให้ชัดในคำตอบท้ายสุด ว่าข้อไหนและเพราะอะไร

## B14 (รอบ 2, cyolo1)
ckcheck)
- /workspace/plans/id12-roadcount-a/app/hw/test/TEST-PLAN.md (ผลของ B13: Test Plan ≥30 เคส + Charters + Exploration (ตรวจไขว้ต่างค่าย))
บล็อกนี้เป็นบล็อกรวมระบบ/ทดสอบสุดท้าย (รันคนเดียว) แก้ไฟล์ของบล็อกอื่นได้เท่าที่จำเป็นเพื่อรวมและทดสอบ
ห้ามทำงานนอกโฟลเดอร์ app/ ของแผนนี้
เมื่อเสร็จ ตอบสั้น ๆ 1–2 บรรทัดว่าเขียนไฟล์อะไร (path) และผ่านเกณฑ์เสร็จหรือไม่

[รอบที่ 2 — เปลี่ยนบัญชีเป็น cyolo1 เพราะ yolo2 ชน session limit] มีไฟล์ที่ทำไว้แล้วจากรอบแรกใน hw/ (ประมาณ 78 ไฟล์ใหม่ในรอบนั้น) ให้ตรวจสิ่งที่มีอยู่ก่อน แล้วต่อเติมเฉพาะส่วนที่ขาดตามเกณฑ์เสร็จ ห้ามเริ่มใหม่หรือเขียนทับของที่ถูกต้อง ห้ามติดตั้งแพ็กเกจจากอินเทอร์เน็ตถ้าไม่มีในเครื่อง (ใช้ที่ติดตั้งแล้วใน container เช่น Playwright) เขียน PLAN-REVIEW.md ให้ตรงบัญชีจริงใน ledger.jsonl (ผู้เขียน Test Plan = yolo/Claude, ผู้ตรวจ = cyolo1/Codex) ข้อไหนทดสอบไม่ได้หรือไม่ผ่านให้ระบุตามจริงใน TEST-REPORT.md ห้ามแก้ผลที่คาดหวังเพื่อให้ผ่าน

## B14 (รอบ 3, cyolo1)
 — ต่อเติม] ผลรอบก่อนอยู่ใน hw/test/TEST-REPORT.md และ hw/DELIVERY.md: รัน Playwright ได้ 57 จาก 118 เคส, ผ่าน 55, TC-SYS-2 และ TC-SEC-2 ผิดที่สคริปต์ (regex พอร์ตไม่ตรงรูปแบบ docker compose ps; การตรวจความลับกว้างเกินไป), BUG-HUNT แบบ blind พบ 2 จาก 3 กติกา (ไม่ได้รัน G6), clean clone ยังไม่ยืนยัน ให้ทำต่อเฉพาะส่วนที่ขาด: (1) รันเคสที่ยังไม่ได้รันให้ครบทุก TC ในแผน พร้อม GIF ต่อเคส (960px 10fps ≤3MB) แบ่งรันเป็นชุดย่อยถ้าจำเป็น (2) แก้สคริปต์ทดสอบ 2 ตัวนั้นให้ตรวจถูกต้อง โดยไม่ลดเกณฑ์และไม่แก้ผลที่คาดหวัง (3) รัน BUG-HUNT ให้ครอบคลุม G6 แล้วระบุกติกาผิดครบ 3 ข้อตาม BUG_MODE=1 พร้อมหลักฐาน (4) ทำ clean clone: git clone ลงโฟลเดอร์ใหม่จาก working tree ที่ commit ไว้ในที่ชั่วคราว (git init+add+commit ในสำเนาชั่วคราวได้ ห้ามแตะ git ของ repo จริง) แล้ว docker compose up -d --build จับเวลาจน /api/health ตอบ 200 และรันเคส TC-SYS ตามแผน (5) อัปเดต TEST-REPORT.md DELIVERY.md EXPLORATION.md BUG-HUNT.md rubric-check.md ให้ตรงผลจริง ข้อไหนทำไม่ได้หรือไม่ผ่านให้ระบุตามจริง ห้ามแก้ไฟล์ของบล็อกอื่นยกเว้นบั๊กที่ทดสอบพบ (บันทึกใน TEST-REPORT.md) ห้ามติดตั้งแพ็กเกจจากอินเทอร์เน็ตถ้าไม่มีในเครื่อง ห้ามแตะชุดลับ ห้าม push ห้ามใช้ GPU

## B14 (รอบ 4, cyolo1)
 — เขียนสคริปต์ที่ขาด] ผลรอบก่อนอยู่ใน hw/test/TEST-REPORT.md: ผ่าน 69/119, TC-SEC-2 ถูกจัดเป็นแผนกำกวม, BUG-HUNT พบ R1 R2 แต่ G6 จับไม่ได้ เพราะไม่มีสคริปต์ TC-G6-2 งานรอบนี้เน้นเขียนสคริปต์ Playwright/API ที่ขาดสำหรับกลุ่ม G4 (TC-G4-1 TC-G4-2 TC-G4-4), G5 (TC-G5-1..6), G6 (TC-G6-1 3 4 5 6), G8 (TC-G8-1..10), G9 (TC-G9-1 2 4 5 6 8), G10 (TC-G10-1..3), G11 (TC-G11-1 2) ตามขั้นตอนใน hw/test/TEST-PLAN.md และใช้ test API/dispatcher ตาม CONTRACT.md แล้วรันให้ครบพร้อม GIF ต่อเคส (960px 10fps ≤3MB) ผลที่คาดหวังต้องตรงแผน ห้ามปรับผลที่คาดหวังเพื่อให้ผ่าน ถ้าเว็บทำผิดจากสัญญาให้บันทึกเป็นข้อบกพร่องของเว็บ และแก้ไฟล์บล็อกอื่นได้เฉพาะบั๊กที่พบ (บันทึกใน TEST-REPORT.md) หลังจากนั้นรัน BUG-HUNT ซ้ำเฉพาะ G6 ด้วย BUG_MODE=1 แล้วอัปเดต BUG-HUNT.md TEST-REPORT.md DELIVERY.md rubric-check.md ตามผลจริง กลุ่มโครงสร้าง (RES NGX LB FO TEL FLT OUT BLD TAPI SEC-1 SYS-1) ยังไม่ต้องทำรอบนี้ ห้ามติดตั้งแพ็กเกจจากอินเทอร์เน็ตถ้าไม่มีในเครื่อง ห้ามแตะชุดลับ ห้าม push ห้ามใช้ GPU

## B14 (รอบ 5, cyolo1)
 — ส่วนที่เหลือ] ผลรอบก่อนใน hw/test/TEST-REPORT.md: ผ่าน 104/119 เหลือไม่ได้รัน 13 เคส (กลุ่มโครงสร้าง เช่น TC-RES-1..3, TC-NGX-1, TC-LB-1, TC-FO-1, TC-TEL-1, TC-FLT-1, TC-OUT-1, TC-BLD-1, TC-TAPI-2, TC-SEC-1) งานรอบนี้: (1) เขียนสคริปต์และรันเคสที่เหลือทั้งหมดที่ทำได้ในโหมดจำลองบน stack ปัจจุบัน พร้อม GIF ต่อเคส (960px 10fps ≤3MB) เคสที่ต้อง NGINX/จริง/GPU/Vast ให้ทดสอบเท่าที่ทำได้กับ mock-ai และ nginx ใน compose แล้วระบุข้อจำกัดตามจริง (2) รัน BUG-HUNT ซ้ำด้วย BUG_MODE=1 ให้ครอบคลุม G6 (TC-G6-x ทั้งชุด) แล้วระบุว่าจับกติกาผิดได้กี่ข้อจาก 3 พร้อมหลักฐาน/วิดีโอ และอัปเดต BUG-HUNT.md โดยบอกตามจริงว่ารอบนี้ไม่ใช่ blind เพราะเอกสารบั๊กถูกเปิดไปแล้ว (3) ไม่ต้องทำ clean clone รอบนี้ (TC-SYS-1 ให้ระบุว่ารอทำ) (4) อัปเดต TEST-REPORT.md DELIVERY.md rubric-check.md EXPLORATION.md ให้ตรงผลจริง ห้ามปรับผลที่คาดหวังเพื่อให้ผ่าน ข้อไหนล้มเพราะเว็บให้บันทึกเป็นข้อบกพร่องของเว็บ แก้ไฟล์ของบล็อกอื่นได้เฉพาะบั๊กที่พบและบันทึกใน TEST-REPORT.md ห้ามติดตั้งแพ็กเกจจากอินเทอร์เน็ตถ้าไม่มีในเครื่อง ห้ามแตะชุดลับ ห้าม push ห้ามใช้ GPU

## B06 (รอบ 3, cyolo1)
ข้อบกพร่องที่ B14 ตรวจพบ] อ่าน hw/test/TEST-REPORT.md (หัวข้อ TC-FLT-1 และ TC-BLD-1) และ /workspace/final-hw/brief-a/WEB-SPEC.md แล้วแก้ใน hw/app/web (pages/index.jsx และไฟล์ UI ที่เป็นของบล็อกนี้ ถ้าต้องแตะ server.mjs เพื่อให้ตัวกรองทำงานให้แก้เท่าที่จำเป็นและเขียนบอกท้ายคำตอบ): (1) หน้าผล /results ต้องมีตัวกรองสถานะตาม FR-23 และ data-testid/data-* ตรงตาราง WEB-SPEC.md ทุกแถว โดยยังไม่แบ่งหน้า (2) build-stamp ต้องปรากฏท้ายทุกหน้า รวมถึงหน้า 403 และหน้าล็อกอิน ห้ามค่าว่าง ถ้ายังไม่มี commit ให้ใช้ค่าจาก env ตาม CONTRACT.md ห้ามรบกวนฟีเจอร์เดิมและ data-testid เดิม ห้ามแตะชุดลับ ห้าม push ห้ามใช้ GPU ตอบท้ายระบุไฟล์ที่แก้ทั้งหมด

## B14 (รอบ 6, cyolo1)
 — ตรวจซ้ำหลังแก้เว็บ] B06 แก้เว็บแล้วเพื่อปิด TC-FLT-1 (เพิ่ม data-testid=results-status-filter ในหน้า /results ผ่าน components/filter-results.mjs และ server.mjs) และ TC-BLD-1 (build-stamp ในหน้า 403) งานรอบนี้: (1) build/รัน stack ใหม่ด้วยโค้ดปัจจุบัน แล้วรันชุด Playwright e2e ทั้งหมดที่มีอยู่ซ้ำ (BUG_MODE=0) เพื่อตรวจ regression โดยเฉพาะ data-testid/data-* เดิมตาม WEB-SPEC.md ว่าไม่เสียหาย (2) ตรวจ TC-FLT-1 และ TC-BLD-1 ใหม่ พร้อม GIF (3) อัปเดต TEST-REPORT.md DELIVERY.md rubric-check.md ให้ตรงผลจริง ข้อไหนล้มเพราะเว็บให้บันทึกเป็นข้อบกพร่องเว็บและระบุชัด ห้ามปรับผลที่คาดหวังเพื่อให้ผ่าน แก้ไฟล์ของบล็อกอื่นไม่ได้ ถ้าพบบั๊กให้บันทึกเท่านั้น (4) ยังไม่ทำ clean clone รอบนี้ (TC-SYS-1 รอทำตอนมี network) ห้ามติดตั้งแพ็กเกจจากอินเทอร์เน็ตถ้าไม่มีในเครื่อง ห้ามแตะชุดลับ ห้าม push ห้ามใช้ GPU ตอบท้ายระบุจำนวนผ่าน/ล้ม และเคสที่ถอยหลังถ้ามี

## B14 (รอบ 7, yolo1)
 — clean clone] repo /workspace/final-hw/track-a (= app/ ของแผนนี้) ตอนนี้มี commit ในเครื่องแล้ว (HEAD ad37e0e) ขอบเขตรอบนี้แคบ: (1) ทำ TC-SYS-1 ตามแผนใน hw/test/TEST-PLAN.md: git clone จาก repo นี้ลงโฟลเดอร์ใหม่ชั่วคราวนอก repo (เช่น /tmp/clean-clone ห้ามแก้ git ของ repo จริง ห้ามเพิ่ม remote ห้าม push) แล้วใน hw/app รัน docker compose up -d --build โดยจับเวลาจนกว่า /api/health จะตอบ 200 ต้องไม่เกิน 600 วินาที บันทึกเวลา เอาต์พุตสั้น ๆ และ GIF ตามเกณฑ์ในหลักฐาน (2) ใน clone นั้นตรวจ TC-BLD-1 ว่า build-stamp แสดงรหัส commit แบบสั้น 7 ตัวอักษร hex ไม่ใช่ unknown (ถ้า compose ต้องส่ง GIT_COMMIT ให้ใช้ค่าจาก git ใน clone ตามที่ CONTRACT.md กำหนด ถ้าไม่ตรงให้บันทึกเป็นข้อบกพร่องของเว็บ/compose อย่าแก้ไฟล์บล็อกอื่น) (3) รัน TC-SYS ที่เหลือและชุดเคสหลัก (smoke) กับ stack จาก clone เพื่อยืนยันว่าตรงกับของเดิม (4) ปิด stack และลบ clone ชั่วคราวเมื่อเสร็จ (5) อัปเดต TEST-REPORT.md DELIVERY.md rubric-check.md ตามผลจริง ห้ามปรับผลที่คาดหวัง ห้ามแตะชุดลับ ห้าม push ห้ามใช้ GPU ตอบท้ายระบุเวลา up→health และผลของ TC-SYS-1/TC-BLD-1

## B08 (รอบ 2, cyolo1)
จาก smoke test บน CPU] รัน  (engine ultralytics 8.3.230 CPU) ได้ 23/24: เช็ก 'val-log.csv' ล้ม เพราะ val-log.csv มี 3 แถวทั้งที่เทรน 2 epoch สาเหตุที่น่าจะเป็น: Ultralytics เรียก callback on_fit_epoch_end อีกครั้งตอน final validation ของ best.pt หลังเทรนจบ (ฟังก์ชัน final_eval) hook ใน TrainRun.on_fit_epoch_end (ประมาณบรรทัด 845 ของ train.py) จึงบันทึกแถว epoch เกิน งานรอบนี้: แก้ hook ให้บันทึก val-log.csv และสถานะ epoch เฉพาะรอบ epoch ปกติของการเทรนเท่านั้น (เช่นเทียบ trainer.epoch กับ trainer.epochs หรือข้ามเมื่ออยู่ในช่วง final_eval/ซ้ำ epoch เดิม) ต้องไม่กระทบ resume, การคำนวณ epoch ตามเวลา, train-log.csv และไฟล์ M2 อื่น แล้วเพิ่ม/ปรับ test ใน smoke ให้ตรวจเรื่องนี้ ตรวจด้วยการรัน smoke ด้วย venv /root/venv-smoke/bin/python (มี torch CPU + ultralytics 8.3.230 ติดตั้งแล้ว ห้ามติดตั้งเพิ่มจากอินเทอร์เน็ต) ให้ได้ 24/24 ห้ามแตะไฟล์ของบล็อกอื่น ห้ามใช้ข้อมูลจริง/ชุดลับ/GPU ตอบท้ายระบุผล smoke และไฟล์ที่แก้

## B08 (รอบ 2, cyolo1) — ฉบับแก้ไข (ฉบับก่อนหน้าคำสั่งใน backtick หายเพราะ shell)
[รอบที่ 2 — แก้บั๊กที่พบจาก smoke test บน CPU] รัน `python3 hw/app/ai/train/train.py smoke --source synthetic` ด้วย /root/venv-smoke/bin/python (engine ultralytics 8.3.230 CPU) ได้ 23/24: เช็ก 'val-log.csv' ล้ม เพราะ val-log.csv มี 3 แถวทั้งที่เทรน 2 epoch สาเหตุที่น่าจะเป็น: Ultralytics เรียก callback on_fit_epoch_end อีกครั้งตอน final validation ของ best.pt หลังเทรนจบ (ฟังก์ชัน final_eval) hook ใน TrainRun.on_fit_epoch_end (ประมาณบรรทัด 845 ของ hw/app/ai/train/train.py) จึงบันทึกแถว epoch เกิน งานรอบนี้: แก้ hook ให้บันทึก val-log.csv และสถานะ epoch เฉพาะรอบ epoch ปกติของการเทรนเท่านั้น (เช่นเทียบ trainer.epoch กับ trainer.epochs หรือข้ามเมื่ออยู่ในช่วง final_eval หรือซ้ำ epoch เดิม) ต้องไม่กระทบ resume, การคำนวณ epoch ตามเวลา, train-log.csv และไฟล์ M2 อื่น แล้วเพิ่มหรือปรับการตรวจใน smoke ให้ครอบคลุมเรื่องนี้ ตรวจด้วยการรัน smoke ให้ได้ 24/24 (venv /root/venv-smoke มี torch CPU + ultralytics 8.3.230 ติดตั้งแล้ว ห้ามติดตั้งเพิ่มจากอินเทอร์เน็ต) ห้ามแตะไฟล์ของบล็อกอื่น ห้ามใช้ข้อมูลจริง ชุดลับ หรือ GPU ตอบท้ายระบุผล smoke และไฟล์ที่แก้
