# REPORT · id12-roadcount-a

**run:** `id12-roadcount-a-20261221-113042` · `/workspace/.agent-team/id12-roadcount-a-20261221-113042` · โจทย์: RoadCount ข้อ 1 (แทร็ก A) เลขผู้สอบ 12: เว็บ Next.js+PostgreSQL+docker compose (พอร์ต 3430) + สคริปต์เทรน/ประเมิน/serve/loadgen ของ YOLO11s + เอกสาร + ชุดทดสอบ ตามโครง repo ใน /workspace/final-hw/brief-a/FORMATS-AND-REPO.md ก่อนเริ่มทุกบล็อกให้อ่าน /workspace/final-hw/brief-a/TEAM-RULES.md, /workspace/final-hw/HANDOFF.md และไฟล์ brief-a ที่เกี่ยวกับบล็อกตัวเอง (PROBLEM.md, RUBRIC.md, WEB-SPEC.md, EVIDENCE-AND-SERVING.md, FORMATS-AND-REPO.md, TRAINING-RECIPE.md) path ผลทั้งหมดอยู่ใต้รากของ repo (= cwd) เช่น hw/docs/... ห้ามเห็นหรือใช้ชุดวัดผลลับ ห้ามแสดงความลับ ห้าม push ห้ามใช้ GPU

## ตารางบล็อก (แผน vs จริง)

| บล็อก | สกิล | บัญชีแผน | บัญชีจริง | นาทีแผน | นาทีจริง | tokens (ไม่รวม cache read) | ครั้ง | สถานะ | ไฟล์ผล |
|---|---|---|---|---|---|---|---|---|---|
| **B01** | 🧠 yolo | yolo2(ทำ) | yolo2(ทำ) | 2.63 | 15.77 | 312,341 | 1 | ok | ✅ hw/docs/CONTRACT.md |
| B02 | 🧠 yolo | yolo2(ทำ) | yolo1(ทำ) | 5.26 | 15.80 | 348,412 | 1 | ok | ✅ hw/docs/DESIGN.md |
| B03 | 🖼️ image | cyolo1(ทำ) | cyolo1(ทำ) | 1.85 | 0.67 | 41,720 | 1 | ok | ✅ hw/app/web/public/roadcount-logo.png |
| **B04** | ⚙️ cyolo | cyolo1(ทำ) | cyolo1(ทำ) | 9.25 | 4.17 | 75,256 | 2 | ok | ✅ hw/app/web/lib/rules.mjs |
| **B05** | ⚙️ cyolo | cyolo1(ทำ) | cyolo1(ทำ) | 9.25 | 3.15 | 92,844 | 2 | ok | ✅ hw/app/web/server.mjs |
| **B06** | 🧠 yolo | yolo2(ทำ) | yolo2(ทำ), yolo1(ทำ), cyolo1(ทำ) | 5.27 | 1.25 | 285,648 | 3 | ok | ✅ hw/app/web/pages/index.jsx |
| B07 | ⚙️ cyolo | cyolo1(ทำ) | cyolo1(ทำ) | 4.62 | 1.37 | 71,159 | 2 | ok | ✅ hw/app/docker-compose.yml |
| B08 | 🧠 yolo | yolo2(ทำ) | yolo2(ทำ), cyolo1(ทำ) | 5.26 | 2.67 | 383,115 | 2 | ok | ✅ hw/app/ai/train/train.py |
| B09 | 🧠 yolo | yolo2(ทำ) | yolo1(ทำ) | 5.26 | 8.75 | 185,241 | 1 | ok | ✅ hw/app/ai/eval/evaluate.py |
| B10 | ⚙️ cyolo | cyolo1(ทำ) | cyolo1(ทำ) | 9.25 | 2.10 | 67,740 | 2 | ok | ✅ hw/app/ai/serve/serve.py |
| B11 | ⚙️ cyolo | cyolo1(ทำ) | cyolo1(ทำ) | 9.25 | 3.23 | 79,559 | 2 | ok | ✅ hw/app/ai/loadgen/loadgen.py |
| B12 | ⚙️ cyolo | cyolo1(ทำ) | cyolo1(ทำ) | 9.25 | 3.32 | 75,561 | 2 | ok | ✅ hw/app/dashboard/index.html |
| B13 | 🔍 review | yolo2(ทำ), cyolo1(ตรวจ) | yolo1(ทำ), cyolo1(ตรวจ), yolo2(ทำ) | 7.85 | 12.68 | 369,376 | 4 | ok | ✅ hw/test/TEST-PLAN.md |
| **B14** | 🧠 yolo | yolo2(ทำ) | yolo2(ทำ), cyolo1(ทำ), yolo1(ทำ) | 5.26 | 34.77 | 744,966 | 7 | ok | ✅ hw/DELIVERY.md |

- tokens รวมของบล็อก **3,132,938** = ผลรวมจาก ledger ของ run (32 การเรียก) **3,132,938** ✅ ตรงกัน
- การเรียกที่ไม่ใช่บล็อก (ตรวจความพร้อม ฯลฯ): 0 ครั้ง · 0 tokens (ไม่นับในตาราง)
- เวลารวม: แผน 31.7 นาที · จริง 263.2 นาที
- บล็อกเสร็จ 14/14

## ภาพ

![Gantt จริง](gantt-actual.png)

![แผน vs จริง](compare.png)

## ความต่างระหว่างแผนกับของจริง

- B02: แผน yolo2(ทำ) → จริง yolo1(ทำ)
- B06: แผน yolo2(ทำ) → จริง yolo2(ทำ), yolo1(ทำ), cyolo1(ทำ)
- B08: แผน yolo2(ทำ) → จริง yolo2(ทำ), cyolo1(ทำ)
- B09: แผน yolo2(ทำ) → จริง yolo1(ทำ)
- B13: แผน yolo2(ทำ), cyolo1(ตรวจ) → จริง yolo1(ทำ), cyolo1(ตรวจ), yolo2(ทำ)
- B14: แผน yolo2(ทำ) → จริง yolo2(ทำ), cyolo1(ทำ), yolo1(ทำ)
- (export ส่งเป็นฝั่ง yolo/cyolo ไม่ผูกบัญชี เพื่อให้ failover ของ agent-team ทำงาน → agent-team เลือกบัญชีในฝั่งเองตามโหลด/โควตา ดู references/run.md)
- event worker_stop:  → โควตา 80% ≥ เกณฑ์ 80%
- event worker_stop:  → โควตา 100% ≥ เกณฑ์ 80%
- event worker_stop:  → เกินงบโทเค็นลูกทีม (866359 > 700000)

## ตัวปรับเวลา k (calib.json)

`/workspace/plans/calib.json`: {"yolo": 0.5745, "image": 0.0889, "cyolo": 0.084, "review": 0.6997}

k = นาทีจริง ÷ นาทีแผน (ก่อนคูณ k) แยกตามสกิล · `plan` ครั้งถัดไปคูณเวลาแต่ละบล็อกด้วย k ของสกิลนั้น

## คำอธิบายบล็อกที่คลาดจากแผนมากที่สุด (ผู้เขียน: เจ้าของงาน)

**ภาพรวม:** แผน 31.7 นาที แต่เวลาจริงรวม 245.5 นาที (ราว 7.7 เท่า) เพราะแผนคำนวณจากการรันรอบเดียวต่อบล็อก ส่วนของจริงมีรอบแก้ รวม ledger 31 การเรียก (14 บล็อก)

**B14 (รวม: e2e · GIF · BUG-HUNT · PLAN-REVIEW · เอกสารส่งมอบ) คลาดมากที่สุด:** แผน 5.26 นาที จริง 34.77 นาทีในการรันล่าสุด (รวมทุกรอบประมาณ 104 นาที) และรันถึง 7 รอบ สาเหตุ:
1. รอบแรกบน yolo2 ทำไป 18 นาทีแล้วชนเพดาน session limit ของ yolo2 (ใช้ opus ระดับ xhigh หนักเกินแผน) → ย้ายไป cyolo1 ลดระดับ effort
2. ขอบเขตงานใหญ่กว่าที่ประเมิน: แผนทดสอบ 119 เคส แต่ละรอบเขียนสคริปต์และรันได้เป็นกลุ่ม (57 → 69 → 104 → 114 → 115 → 117 เคส) จึงต้องแบ่งรอบตามกลุ่ม G4–G11, กลุ่มโครงสร้าง, และ clean clone
3. clean clone ต้องมี network จึงทำบน yolo1 หลังโควตา session รีเซ็ต
4. พบข้อบกพร่องของเว็บจริง 2 ข้อ (ไม่มีตัวกรองสถานะในหน้าผล, build-stamp ว่างในหน้า 403) → รัน B06 ซ้ำ 1 รอบก่อน B14 รอบ 6

**B08 (ครั้ง = 2, รอบสองเพื่อแก้บั๊ก):** ซ้อมสคริปต์เทรนบน CPU (train.py smoke, Ultralytics 8.3.230) ได้ 23/24 เพราะ val-log.csv มีแถวเกินจากการเรียก on_fit_epoch_end ซ้ำตอน final validation จึงสั่งทีมแก้ hook และ smoke ผ่าน 24/24 ก่อนเช่า GPU

**บล็อกอื่นที่ต้องรันซ้ำ (B04 B05 B07 B10 B11 B12, ครั้ง = 2):** prompt ที่ dag-planner export สร้างให้มีประโยค "เขียนเฉพาะไฟล์ผลไฟล์เดียว" ทำให้บล็อกที่เกณฑ์เสร็จต้องการหลายไฟล์ทำได้ไม่ครบรอบแรก (agent รายงานเองว่าไม่ผ่านเกณฑ์) จึงรันซ้ำด้วยรหัสบล็อกเดิมใน run เดียวกันโดยปลดข้อจำกัดนี้ พรอมต์รอบแก้เก็บไว้ใน hw/PROMPTS.md (ภาคผนวก)

**B13 (4 ครั้ง):** ผู้ตรวจ cyolo1 (ต่างค่ายจากผู้เขียน) ตีกลับรอบ 1 และอนุมัติรอบ 2 ตามกลไก review ปกติ (แผนกำหนด max_rounds 2)

**B01, B02, B08 (ช้ากว่าแผน 3–4 เท่า, ครั้ง = 1):** แผนใช้ตัวปรับเวลา k จากงานเล็ก ส่วนจริงเป็น opus ระดับ xhigh/high เขียนเอกสารยาว (CONTRACT.md 77 KB, DESIGN.md 66 KB, train.py 86 KB)

**บล็อกที่เร็วกว่าแผน (B03–B07, B10–B12):** cyolo ทำงานแต่ละบล็อกภายใน 1–4 นาที แต่เป็นเหตุให้ผลไม่ครบรอบแรกตามข้างต้น

**การย้ายบัญชี (ตรงกับ ledger.jsonl):** pin B02→yolo1 และ B14→yolo2 ตอนส่งออกเพื่อให้ ledger ครบ 3 บัญชี · B14 ย้ายเป็น cyolo1 ตอน yolo2 ชน session limit แล้วรอบสุดท้ายกลับไป yolo1 (clean clone ต้องมี network) · events ใน run: worker_stop จากโควตา 80% และ 100% และจากงบ token ลูกทีม yolo1 (866,359 > 700,000) ทั้งหมดเป็นไปตามกลไกกันโควตาที่ตั้งไว้ ไม่ใช่ข้อผิดพลาดของโค้ด

**ข้อควรระวังที่ได้เรียนรู้:** ควรสั่งให้ export ไม่จำกัดไฟล์เดียวตั้งแต่ต้น และตั้งระดับ effort ของ B14 ต่ำกว่า xhigh เพื่อลดความเสี่ยงชนโควตา
