# TEST-PLAN · RoadCount (ข้อ 1 · แทร็ก A · เลขผู้สอบ 12)

| เรื่อง | ค่า |
|---|---|
| ผู้เขียน | Claude Code (ค่าย Anthropic) บัญชี `yolo1` รอบ 1 · บัญชี `yolo2` รอบแก้ไข 2 (บล็อก B13) |
| ผู้ตรวจไขว้ (ต่างค่าย · D3) | Codex CLI (ค่าย OpenAI) บัญชี `cyolo1` · ข้อบกพร่องที่พบและผลการแก้อยู่ในหัวข้อ 12 · B14 คัดลอกลง [`PLAN-REVIEW.md`](PLAN-REVIEW.md) พร้อมอ้าง `ledger.jsonl` |
| ผู้รันทดสอบ | บล็อก B14 (`hw/test/e2e/` · [`TEST-REPORT.md`](TEST-REPORT.md) · GIF ใน `hw/evidence/gif/TC-*.gif`) |
| อ้างอิง | `PROBLEM.md` §4–§9 · กติกากลาง G1–G12 · ข้อกำหนดของเว็บเพื่อการตรวจ (V1–V17) · [`REQUIREMENTS.md`](../docs/REQUIREMENTS.md) (FR-01–FR-23 · BR R1–R4 G1–G12 · NFR-01–NFR-10) · [`TEST-DATA.md`](../docs/TEST-DATA.md) · [`DESIGN.md`](../docs/DESIGN.md) §9–§10 · [`CONTRACT.md`](../docs/CONTRACT.md) §3 §5 §8 |
| Charter สำรวจ | [`CHARTERS.md`](CHARTERS.md) (6 ใบ) → ผลสำรวจใน [`EXPLORATION.md`](EXPLORATION.md) |

ผู้เขียนแผนนี้ **ไม่ได้เปิด** `BUGS-SECRET.md` และ `bug-rules.mjs` · ค่าที่คาดหวังทุกข้อคำนวณจากไฟล์โจทย์และ `REQUIREMENTS.md` เท่านั้น · **ห้ามแก้ผลที่คาดหวังเพื่อให้ผ่าน** ถ้าผลที่คาดผิดจริงให้จัดเป็น "แผนผิด" ใน `TEST-REPORT.md` พร้อมเหตุผลอ้างไฟล์โจทย์

---

## 1. วัตถุประสงค์และขอบเขต

**วัตถุประสงค์:** ยืนยันว่าเว็บ RoadCount โหมดจำลอง (`AI_MODE=mock`) ทำตาม R1–R4 · G1–G12 · FR-01–FR-23 ที่ค่าขอบทุกจุด · ผ่านสิ่งที่ชุดทดสอบของผู้สอนตรวจ (V1–V17) · และสคริปต์ AI (เทรน · วัดผล · serve · loadgen) คำนวณถูกบน CPU ก่อนเช่าเครื่อง

| ในขอบเขต | นอกขอบเขต (เหตุผล) |
|---|---|
| เว็บโหมดจำลองทั้ง 5 service (`web` `db` `nginx` `mock-ai-0` `mock-ai-1`) ผ่าน UI และ API | ค่าจริงของ p95 · ความจุ · Failover บน GPU (NFR-01 NFR-03 ส่วน GPU) → วัดในระยะ C บนเครื่องเช่า หลักฐานใน `hw/results/serving/` |
| ฟังก์ชันกติกา (`rules.mjs` · `rules.py`) ด้วย `hw/test/vectors/rules-vectors.json` | `status_agreement` จริงบนชุดวัดผลลับ (NFR-02) → ผู้สอนวัด · **ห้ามเห็นหรือใช้ชุดวัดผลลับ** |
| ตรรกะของสคริปต์ AI บน CPU (stub engine · ข้อมูลสังเคราะห์) | การเทรนจริง (ต้องใช้ GPU) |
| `BUG_MODE=1` (BUG-HUNT) | การทดสอบความปลอดภัยเชิงลึก (pentest) |

---

## 2. สภาพแวดล้อมและข้อมูลทดสอบ

| เรื่อง | ค่า |
|---|---|
| การเปิดระบบ | `cd hw/app && cp .env.example .env && docker compose up -d --build` ใน clone สะอาด · ไม่แก้ไฟล์ใด |
| ค่า env | `AI_MODE=mock` · `ENABLE_TEST_API=1` · `TEST_KEY=hw-test-key` · `BUG_MODE=0` (รอบ A และรอบ C) · `BUG_MODE=1` (เฉพาะรอบ B ของ TC-BUG-1) · `MOCK_DELAY_MS=200` · ดูหัวข้อ 2.1 |
| URL | `http://127.0.0.1:3430` |
| บัญชี | `staff1` (U1) · `staff2` (U2) · `reviewer1` · `admin1` · รหัสผ่าน `Hw-test-pass` (เฉพาะโหมดจำลอง) |
| ก่อนทุกหน่วยการรัน (RU) | `POST /api/test/reset` พร้อม `X-Test-Key: hw-test-key` **ครั้งเดียวตอนเริ่ม RU** (ไม่ใช่ก่อนทุก TC) · reset ล้างรายการ ผล ประวัติแก้ผล attempts ตัวนับ upstream · ตั้ง Dispatcher ให้ทำงาน · `last_seq=0` · **ไม่ล้าง session** จึงต้องล็อกอินใหม่ทุกครั้งที่ TC ระบุบัญชีอื่น (CONTRACT §3 · §6) · TC ที่ต้องใช้ผลของ TC ก่อนหน้าอยู่ใน RU เดียวกัน ดูหัวข้อ 2.2 |
| ไฟล์ทดสอบ | สร้างตอนรันด้วยตัวสร้างใน `TEST-DATA.md` §7 (Python + Pillow) · ภาพ JPEG/PNG จริงที่ header ถูกต้อง · R1–R3 ใช้ 640 × 640 · ชื่อซ้ำต่อท้าย `_01` `_02` … (ไม่เปลี่ยนผลของ mock) · ไม่ commit ไฟล์ 5 MB |
| การรอผล | poll `result-row` (หรือ `GET /api/items`) ทุก 500 ms จนทุกแถวของชุดมี `data-status` ∈ {`OK` `WARN` `ALERT` `INVALID` `ERROR`} · เพดานรอ 60 วินาทีต่อชุด ≤ 30 ภาพ (เกิน = ไม่ผ่าน) |
| เครื่องมือ | `@playwright/test` (UI + `request` สำหรับ API) · `node --test` (vector JS) · `pytest`/`python3 -m` (vector Python · สคริปต์ AI) · `docker compose` (SYS) |
| หลักฐาน | GIF ทุก TC: 960 px · 10 fps · ≤ 3 MB · ชื่อ `hw/evidence/gif/<TC-ID>.gif` · TC ระดับ API/UNIT/SCR/SYS บันทึกหน้าแสดงผลการรัน (HTML ที่ Playwright เปิด) เป็น GIF |

### 2.1 รอบการรัน (แยก `BUG_MODE=0` กับ `BUG_MODE=1`)

| รอบ | `BUG_MODE` | Test Case ที่รัน | การนับผล |
|---|---|---|---|
| A · รอบหลัก | `0` | **118 ข้อ** = ทุกข้อในหัวข้อ 4 ยกเว้น TC-BUG-1 · เรียงตาม RU ในหัวข้อ 2.2 | ผลผ่าน/ไม่ผ่านของแต่ละ TC ลง `TEST-REPORT.md` และนับใน EX-1 – EX-3 |
| B · BUG-HUNT | `1` | ตั้ง `BUG_MODE=1` ใน `.env` → `docker compose up -d --build web` → รัน TC ระดับ `E2E` และ `API` ทั้งหมดของรอบ A อีกครั้ง (ไม่รวม `SYS` `UNIT` `SCR` เพราะ `BUG_MODE` มีผลเฉพาะกติกาฝั่งเว็บผ่าน `active-rules.mjs`) · รันก่อนเปิด `BUGS-SECRET.md` · ผลเก็บใน `hw/test/evidence/bughunt/` | **ไม่นับ**เป็นผลของ TC เหล่านั้นใน `TEST-REPORT.md` · TC ที่ล้มในรอบนี้ถือเป็น "ผลที่คาด" ของ TC-BUG-1 · รายชื่อ TC ที่ล้มและกติกาที่เกี่ยวข้องบันทึกใน `BUG-HUNT.md` |
| C · ยืนยันกลับ | `0` | ตั้ง `BUG_MODE=0` → `docker compose up -d --build web` → รอ health 200 → รันซ้ำเฉพาะ TC ที่ล้มในรอบ B | ทุกข้อต้องผ่าน · ผลรวมกับรอบ B เป็นผลของ TC-BUG-1 **1 ข้อ** |

ดังนั้น ผลใน `TEST-REPORT.md` มีทั้งหมด **119 ข้อ** = 118 ข้อจากรอบ A + TC-BUG-1 จากรอบ B และ C · TC-BUG-1 ผ่านเมื่อ (1) TC ที่ล้มในรอบ B ครอบคลุม ≥ 3 กติกาที่ต่างกันในกลุ่ม R1–R4 · G3–G6 **และ** (2) TC เหล่านั้นผ่านทุกข้อในรอบ C · ถ้ารอบ B ไม่มี TC ล้มเลย TC-BUG-1 ไม่ผ่าน

### 2.2 หน่วยการรัน (Run Unit · RU) และ TC ที่ขึ้นต่อกัน

หลักการ: (1) reset ครั้งเดียวตอนเริ่ม RU แล้วรัน TC ใน RU ตามลำดับที่เขียน · (2) Playwright ตั้ง `workers: 1` · `fullyParallel: false` · 1 RU = 1 `test.describe` ที่ทำขั้นเตรียมใน `beforeAll` · **ห้ามใช้** `describe.serial` เพราะจะข้าม TC ที่เหลือเมื่อมีข้อหนึ่งล้ม · (3) TC ที่ขึ้นกับ TC ก่อนหน้าต้องตรวจ "เงื่อนไขก่อนเริ่ม" ก่อน ถ้าไม่ตรง (เช่น TC ก่อนหน้าล้มจนข้อมูลผิด) ให้ทำ "ขั้นเตรียมเมื่อรันเดี่ยว" ซึ่งเริ่มจาก reset แล้วจึงรัน TC นั้น และระบุในผลว่า "รันเดี่ยว" · TC ก่อนหน้าที่ล้มไม่ทำให้ TC ที่ขึ้นต่อกันไม่ผ่านไปด้วย · (4) ทุก TC รันเดี่ยวได้ด้วยคำสั่ง `npx playwright test -g "<TC-ID>"` โดยใช้ขั้นเตรียมเมื่อรันเดี่ยว

**RU ที่มี TC มากกว่า 1 ข้อหรือมีข้อขึ้นต่อกัน:**

| RU | ขั้นเตรียมตอนเริ่ม RU (หลัง reset) | TC ตามลำดับ · เงื่อนไขก่อนเริ่ม | ขั้นเตรียมเมื่อรันเดี่ยว |
|---|---|---|---|
| RU-SYS | ไม่ reset · `git clone` ใหม่ (ต้องเป็น RU แรกของรอบ A) | TC-SYS-1 → TC-SYS-2 · ระบบที่เปิดใน TC-SYS-1 ใช้ต่อทั้งรอบ A | TC-SYS-2: `docker compose up -d` แล้วรอ health 200 |
| RU-UNIT | ไม่ใช้เว็บ ไม่ reset | TC-ANS-2 · TC-ANS-3 · TC-G6-7 · TC-G9-7 · TC-AI-1 … TC-AI-5 · TC-SEC-2 (ไม่ขึ้นต่อกัน) | ไม่ต้องเตรียม |
| RU-G4 | หยุด Dispatcher → ส่ง N1–N10 · U1–U5 · U6–U10 ตามหัวข้อ 4.4 → เปิด → รอ 20 แถว | TC-G4-1 → TC-G4-2 → TC-G4-4 · อ่านข้อมูลอย่างเดียว ไม่แก้สถานะ | ทำขั้นเตรียมของ RU ใหม่ทั้งหมด |
| RU-G5 | `staff1` ส่ง 1 ชุด 4 ไฟล์ (`c5_b0_t0_fail2` · `c16_b0_t0_fail2` · `c5_b0_t0_poison` · `c3_b0_t0`) · เริ่ม poll `GET /api/items` ทุก 100 ms ทันทีหลังส่ง | TC-G5-6 (อ่านค่าจาก poll) → TC-G5-1 → TC-G5-2 → TC-G5-3 → TC-G5-4 → TC-G5-5 · ก่อน TC-G5-5 ต้องมีแถว `c5_b0_t0_poison.jpg` สถานะ `ERROR` 1 แถว | TC-G5-5: reset → ส่ง `c5_b0_t0_poison.jpg` → รอ `ERROR` → ทำขั้นตอนของ TC · ข้ออื่น: ทำขั้นเตรียมของ RU |
| RU-G6 | หยุด Dispatcher → ส่งปกติ 30 × 6 ชุด → `telemetry-pending` = 180 | TC-G6-1 (ต้องเป็น 180) → TC-G6-2 (199) → TC-G6-3 (200) → TC-G6-4 (200) → TC-G6-5 (200) → TC-G6-6 (200 · เปิด Dispatcher ในขั้นตอนของ TC) | reset → หยุด → ส่งปกติจน `telemetry-pending` เท่ากับค่าในวงเล็บของ TC นั้น (ชุดละ ≤ 30) → ทำขั้นตอนของ TC · TC-G6-6 ต้องมีด่วน 5 รายการค้างเพิ่มด้วย |
| RU-G8-9 | `staff1` ส่ง `c5_b0_t0.jpg` → `OK` → `reviewer1` แก้ `OK` → `WARN` เหตุผล `abcdefghij` (ขั้นเตรียม ไม่นับเป็นผลของ TC-G8-2) | TC-G8-9 · ก่อนเริ่มต้องเป็น `data-status="WARN"` `data-original-status="OK"` | เหมือนขั้นเตรียมของ RU (TC-G8-9 **ไม่**ใช้ข้อมูลของ TC-G8-2) |
| RU-REP-U2 | `staff2` ส่ง 13 ภาพ 1 ชุด: OK 7 · WARN 3 · INVALID 2 · ERROR 1 (ไฟล์ตามหัวข้อ 4.8) → รอสถานะสุดท้ายครบ | TC-G10-2 → TC-G9-1 → TC-G11-1 (อ่านอย่างเดียว · ต้องรันก่อนแก้ผล) → TC-G9-2 (แก้ 1 รายการ) → TC-G11-2 · ก่อน TC-G9-2 ต้องเป็น U2 `data-n-ok="7"` · ก่อน TC-G11-2 ต้องเป็น U2 `data-n-ok="6"` `data-n-warn="4"` | TC-G9-2: ขั้นเตรียมของ RU · TC-G11-2: ขั้นเตรียมของ RU + แก้ `OK` → `WARN` 1 รายการ (เหตุผล 10 ตัว) |
| RU-G12 | `staff1` ส่ง `c1_b0_t0_s1.jpg` · `staff2` ส่ง `c1_b0_t0_s2.jpg` → รอ `OK` ทั้งคู่ | TC-G12-1 → TC-G12-2 · อ่านอย่างเดียว | ทำขั้นเตรียมของ RU |
| RU-OUT | หยุด Dispatcher → ส่งปกติ 5 | TC-OUT-1 · หลังจบรอ health 200 ก่อน RU ถัดไป | เหมือนขั้นเตรียมของ RU |
| RU-FO | ตรวจว่า `upstream-row` ทั้ง 2 แถว `data-state="up"` | TC-FO-1 · **ล้างหลังจบ:** `docker compose start mock-ai-1` แล้วรอจนทั้ง 2 แถว `up` ก่อน RU ถัดไป (แม้ TC ไม่ผ่าน) | เหมือนขั้นเตรียมของ RU |

**RU เดี่ยว (1 RU ต่อ 1 TC · reset แล้วทำตามคอลัมน์ "ข้อมูล" ของ TC นั้นได้ทันที):** ทุกข้อในหัวข้อ 4.1 · TC-R2-4 … TC-R2-5 · TC-R3-4 · TC-R4-4 … TC-R4-6 · TC-PRI-2 · TC-MOCK-2 · TC-MOCK-3 · TC-ANS-1 · TC-SUB-1 · TC-G1-1 … TC-G1-5 · TC-G2-1 … TC-G2-7 · TC-G3-1 … TC-G3-4 · TC-G4-3 · TC-G8-1 … TC-G8-8 (แต่ละข้อส่ง `c5_b0_t0.jpg` ใหม่แล้วรอ `OK` ก่อนแก้ผล จึงไม่ใช้แถวที่ TC อื่นแก้แล้ว) · TC-G8-10 · TC-G9-3 … TC-G9-6 · TC-G9-8 · TC-G10-1 · TC-G10-3 · TC-AUTH-1 … TC-AUTH-3 · TC-G12-3 · TC-G12-4 (เตรียม: `staff1` ส่ง `c5_b0_t0.jpg` → `OK`) · TC-G12-5 … TC-G12-8 · TC-BLD-1 · TC-RES-1 … TC-RES-3 · TC-TAPI-1 · TC-TAPI-2 · TC-SEC-1 · TC-NGX-1 · TC-LB-1 · TC-TEL-1 · TC-FLT-1

**ลำดับ RU ในรอบ A:** RU-SYS → RU-UNIT → RU เดี่ยวทั้งหมด → RU-G4 → RU-G5 → RU-G6 → RU-G8-9 → RU-REP-U2 → RU-G12 → RU-OUT → RU-FO (2 RU สุดท้ายรีสตาร์ตหรือหยุด service จึงรันท้ายสุด) · ห้ามรัน G9/G10 ระหว่าง 23:55–00:05 น. เวลาไทย (หัวข้อ 10)

**ระดับการทดสอบ (คอลัมน์ "ระดับ")**: `E2E` = ผ่าน UI ด้วย `data-testid` · `API` = ยิง HTTP ตรง · `SYS` = คำสั่ง docker/shell · `UNIT` = ฟังก์ชันล้วน/vector · `SCR` = สคริปต์ AI บน CPU

**ความสำคัญ (คอลัมน์ "P")**: `P1` = Test Case ขั้นต่ำของโจทย์ หรือตรงกับข้อ V ของชุดทดสอบผู้สอน · `P2` = FR/BR ที่เป็น Must · `P3` = เสริมเพื่อจับบั๊กหรือ Should/Could

**คำย่อในผลที่คาด:** "ทุกแถวมาตรฐาน" = `data-status` = `data-original-status` = ผลที่คาด · `data-attempts="1"` · `data-urgent="false"` · `data-unit="U1"` · `data-seq` เป็นจำนวนเต็ม ≥ 1 · `data-upstream` ตรง `^127\.0\.0\.1:8[12]01$` · `data-request-id` ตรง `^[0-9a-f]{32}$` · "ปฏิเสธทั้งชุด" = `submit-error` แสดงข้อความภาษาไทย · จำนวน `result-row` ก่อนและหลังส่งเท่ากัน · API ตอบรหัส error ตาม CONTRACT §3.1

---

## 3. Entry Criteria

| รหัส | เงื่อนไข |
|---|---|
| EN-1 | `GET /api/health` ตอบ 200 `{"status":"ok"}` หลัง `docker compose up -d --build` ใน clone สะอาด |
| EN-2 | ล็อกอินได้ทั้ง 4 บัญชี และ API ทดสอบ (`/api/test/reset` · `/api/test/dispatcher`) ตอบ 200 |
| EN-3 | ตัวสร้างไฟล์ทดสอบ (TEST-DATA §7) รันได้และไฟล์ G2 มีขนาดตรงไบต์ (5,242,879 · 5,242,880 · 5,242,881) |
| EN-4 | `.env` ใช้ `BUG_MODE=0` สำหรับรอบหลัก |

---

## 4. Test Case

### 4.1 Test Case ขั้นต่ำของโจทย์ (PROBLEM.md §9 · 17 ข้อ) · R1–R4 · G7 · โหมดจำลอง

ทุกข้อ: `staff1` ส่งชุดปกติ 1 ไฟล์ทาง `/submit` → รอสถานะสุดท้าย → ตรวจ `result-row` ที่ `data-item` = ชื่อไฟล์ · ผลที่คาดใช้ "ทุกแถวมาตรฐาน"

| รหัส | ทดสอบ | ข้อมูล (ไฟล์ · ขนาดภาพ) | ผลที่คาด | อ้างอิง | P | ระดับ |
|---|---|---|---|---|---|---|
| TC-R1-1 | R1 ใต้เส้น T = 16 | `c15_b0_t0.jpg` · 640 × 640 · T 15 | `OK` | R1 · FR-09 · V2 | P1 | E2E |
| TC-R1-2 | R1 เท่ากับเส้น T = 16 | `c16_b0_t0.jpg` · 640 × 640 | `WARN` | R1 · FR-09 · V2 | P1 | E2E |
| TC-R1-3 | R1 เหนือเส้น T = 16 | `c17_b0_t0.jpg` · 640 × 640 | `WARN` | R1 · FR-09 · V2 | P1 | E2E |
| TC-R1-4 | R1 ใต้เส้น T = 31 | `c30_b0_t0.jpg` · 640 × 640 | `WARN` | R1 · FR-09 · V2 | P1 | E2E |
| TC-R1-5 | R1 เท่ากับเส้น T = 31 | `c31_b0_t0.jpg` · 640 × 640 | `ALERT` | R1 · FR-09 · V2 | P1 | E2E |
| TC-R1-6 | R1 เหนือเส้น T = 31 | `c32_b0_t0.jpg` · 640 × 640 | `ALERT` | R1 · FR-09 · V2 | P1 | E2E |
| TC-R2-1 | R2 ใต้เส้น 40% | `c7_b3_t0.jpg` · 640 × 640 · H 30% (300 ≤ 400) | `OK` | R2 · FR-09 · V3 | P1 | E2E |
| TC-R2-2 | R2 เท่ากับเส้น 40% | `c6_b4_t0.jpg` · 640 × 640 · H 40% (400 = 400 ไม่เกิน) | `OK` | R2 · FR-09 · V3 | P1 | E2E |
| TC-R2-3 | R2 เหนือเส้น 40% | `c5_b5_t0.jpg` · 640 × 640 · H 50% | `WARN` | R2 · FR-09 · V3 | P1 | E2E |
| TC-R3-1 | R3 ใต้เส้น `truck` = 8 | `c9_b0_t7.jpg` · 640 × 640 · T 16 · H 43.8% | `WARN` | R3 · FR-09 · V4 | P1 | E2E |
| TC-R3-2 | R3 เท่ากับเส้น `truck` = 8 | `c8_b0_t8.jpg` · 640 × 640 | `ALERT` | R3 · G7 · FR-09 · V4 | P1 | E2E |
| TC-R3-3 | R3 เหนือเส้น `truck` = 8 | `c7_b0_t9.jpg` · 640 × 640 | `ALERT` | R3 · FR-09 · V4 | P1 | E2E |
| TC-R4-1 | R4 ด้านสั้น 319 | `c5_b0_t0.jpg` · **640 × 319** | `INVALID` | R4 · FR-04 · V5 | P1 | E2E |
| TC-R4-2 | R4 ด้านสั้น 320 | `c5_b0_t0.jpg` · **640 × 320** | `OK` | R4 · FR-04 · V5 | P1 | E2E |
| TC-R4-3 | R4 ด้านสั้น 321 | `c5_b0_t0.jpg` · **640 × 321** | `OK` | R4 · FR-04 · V5 | P1 | E2E |
| TC-PRI-1 | G7 หลายกติกาชนกัน | `c2_b0_t8.jpg` · **640 × 319** (R2 `WARN` · R3 `ALERT` · R4 `INVALID`) | `INVALID` | G7 · R4 · V6 | P1 | E2E |
| TC-MOCK-1 | ชื่อไฟล์ไม่ตรงรูปแบบ | `photo.jpg` · 640 × 640 → ค่าตั้งต้น `c5_b0_t0` | `OK` · `GET /api/items` ได้ `answer` = `{"car":5,"bus":0,"truck":0}` | FR-18 · FR-09 | P1 | E2E |

### 4.2 R1–R4 · G7 · การนับ `answer` (เสริม)

| รหัส | ทดสอบ | ข้อมูล | ผลที่คาด | อ้างอิง | P | ระดับ |
|---|---|---|---|---|---|---|
| TC-R2-4 | R2 ไม่ใช้เมื่อ T = 0 (กันหารศูนย์) | `c0_b0_t0.jpg` · 640 × 640 | `OK` | R2 · R1 | P3 | E2E |
| TC-R2-5 | R2 เลื่อนเป็น `WARN` แม้ T < 16 | `c0_b1_t0.jpg` · 640 × 640 · T 1 · H 100% | `WARN` | R2 | P3 | E2E |
| TC-R3-4 | R3 ชนะ R2 แม้ T < 16 | `c0_b0_t8.jpg` · 640 × 640 · T 8 | `ALERT` | R3 · G7 | P3 | E2E |
| TC-R4-4 | ด้านสั้นเป็นความกว้าง | `c5_b0_t0_w.jpg` · **319 × 640** | `INVALID` | R4 · FR-04 | P3 | E2E |
| TC-R4-5 | อ่านขนาดจาก PNG (IHDR) | `c5_b0_t0.png` · **640 × 319** PNG | `INVALID` | R4 · FR-04 · G2 | P3 | E2E |
| TC-R4-6 | JPEG ที่อ่านขนาดไม่ได้ | `c5_b0_t0_trunc.jpg` = 200 ไบต์แรกของ JPEG จริง (มี `ffd8ff` แต่ไม่มี SOF) | ชุดถูกรับ (ผ่าน magic bytes) · สถานะ `INVALID` | FR-04 · CONTRACT D4 | P3 | E2E |
| TC-PRI-2 | R1 `ALERT` แพ้ R4 | `c31_b0_t0.jpg` · **640 × 319** | `INVALID` | G7 · R4 · R1 | P3 | E2E |
| TC-MOCK-2 | ชื่อมีข้อความต่อท้าย | `c12_b1_t3_a.jpg` · 640 × 640 · T 16 · H 25% | `WARN` · `answer` = `{"car":12,"bus":1,"truck":3}` | FR-18 | P2 | E2E |
| TC-MOCK-3 | ไม่สนตัวพิมพ์ทั้งชื่อและนามสกุล | `C16_B0_T0.JPG` · 640 × 640 | ชุดถูกรับ · `WARN` | FR-18 · G2 | P3 | E2E |
| TC-ANS-1 | กรอบหลอก `conf` 0.12 ของ mock ไม่ถูกนับ | `c3_b2_t1.jpg` · 640 × 640 · ดู `GET /api/items` (`reviewer1`) | `answer` = `{"car":3,"bus":2,"truck":1}` (ไม่ใช่ car 4) · สถานะ `WARN` (H 50%) | FR-08 · FR-18 | P2 | API |
| TC-ANS-2 | ฟังก์ชันกติกา JS ผ่าน vector ร่วม | `node --test` บน `hw/app/web/test/` ด้วย `hw/test/vectors/rules-vectors.json` · รวม `countAnswer`: `conf` = threshold นับ · ต่ำกว่า 0.0001 ไม่นับ · `cls` อื่นไม่นับ | ผ่าน 100% · 0 ข้อล้ม | FR-08 · FR-09 · NFR-09 · R1–R4 · G1–G10 | P2 | UNIT |
| TC-ANS-3 | ฟังก์ชันกติกา Python ผ่าน vector ชุดเดียวกัน | `pytest hw/app/ai/eval/` (`rules.py`) กับ `rules-vectors.json` | ผ่าน 100% · ค่าที่คืนตรงกับ JS ทุก vector | FR-08 · NFR-09 · R1–R3 · G7 | P2 | UNIT |

### 4.3 G1 · G2 · G3 · การรับชุด (`staff1` ทาง `/submit`)

| รหัส | ทดสอบ | ข้อมูล | ผลที่คาด | อ้างอิง | P | ระดับ |
|---|---|---|---|---|---|---|
| TC-SUB-1 | ส่งชุดสำเร็จและผูกเขตของผู้ส่ง | `staff2` ส่ง `c1_b0_t0_01.jpg` `c16_b0_t0_02.jpg` | แสดงผลสำเร็จ (ไม่มี `submit-error`) · `POST /api/batches` 201 `accepted: 2` · 2 แถว `data-unit="U2"` เริ่มที่ `QUEUED`/`PROCESSING` แล้วได้ `OK` · `WARN` · ข้อความ UI ภาษาไทย | FR-03 · FR-05 · NFR-08 | P2 | E2E |
| TC-G1-1 | ชุดว่าง (เส้นล่าง ต่ำกว่า) | ไม่เลือกไฟล์ แล้วกด `submit-send` · และ API `files` 0 ไฟล์ | ปฏิเสธทั้งชุด · API 400 `G1_EMPTY` · 0 แถว | G1 · FR-03 · V7 | P1 | E2E |
| TC-G1-2 | 1 ภาพ (เส้นล่าง เท่ากับ) | `c1_b0_t0_01.jpg` | รับ · 1 แถว `OK` | G1 | P2 | E2E |
| TC-G1-3 | 29 ภาพ (เส้นบน ต่ำกว่า) | `c1_b0_t0_01.jpg` … `_29.jpg` | รับ · 29 แถว | G1 | P2 | E2E |
| TC-G1-4 | 30 ภาพ (เส้นบน เท่ากับ) | `c1_b0_t0_01.jpg` … `_30.jpg` | รับ · 30 แถว · ทุกแถวได้สถานะสุดท้าย `OK` ภายใน **60 วินาที** นับจากกดส่ง | G1 · NFR-05 · V7 | P1 | E2E |
| TC-G1-5 | 31 ภาพ (เส้นบน สูงกว่า) | `c1_b0_t0_01.jpg` … `_31.jpg` | ปฏิเสธทั้งชุด · 400 `G1_TOO_MANY` · 0 แถว | G1 · NFR-07 · V7 | P1 | E2E |
| TC-G2-1 | ขนาด 5 MB − 1 ไบต์ | `c3_b0_t0_size.jpg` JPEG จริงเติมไบต์จนได้ **5,242,879** ไบต์ | รับ · `OK` | G2 | P2 | E2E |
| TC-G2-2 | ขนาด 5 MB พอดี | `c3_b0_t0_size.jpg` JPEG จริง **5,242,880** ไบต์ | รับ · `OK` | G2 · V7 | P1 | E2E |
| TC-G2-3 | ขนาด 5 MB + 1 ไบต์ ในชุดที่มีไฟล์ดี | `c3_b0_t0_size.jpg` **5,242,881** ไบต์ + `c1_b0_t0.jpg` | ปฏิเสธทั้งชุด · 400 `G2_SIZE` · 0 แถว (ไฟล์ดีก็ไม่ถูกบันทึก) | G2 · NFR-07 · V7 | P1 | E2E |
| TC-G2-4 | ไฟล์ผิดชนิด 1 ไฟล์ | `c1_b0_t0.jpg` + `anim.gif` (GIF จริง) | ปฏิเสธทั้งชุด · 400 `G2_TYPE` · 0 แถว | G2 · V7 | P1 | E2E |
| TC-G2-5 | ไฟล์ข้อความ | `c1_b0_t0.jpg` + `notes.txt` | ปฏิเสธทั้งชุด · `G2_TYPE` · 0 แถว | G2 | P2 | E2E |
| TC-G2-6 | นามสกุล `.jpg` แต่เนื้อไม่ใช่ภาพ | `fake.jpg` = ไบต์ข้อความ ASCII 1 KB | ปฏิเสธทั้งชุด · `G2_TYPE` (magic bytes · CONTRACT D5) | G2 | P2 | E2E |
| TC-G2-7 | PNG จริงถูกรับ | `c1_b0_t0.png` · 640 × 640 | รับ · `OK` | G2 | P2 | E2E |
| TC-G3-1 | ชุดด่วน 4 ภาพ (ต่ำกว่าเส้น) | ติ๊ก `submit-urgent` · `c1_b0_t0_u01.jpg` … `_u04.jpg` | รับ · 4 แถว `data-urgent="true"` | G3 | P2 | E2E |
| TC-G3-2 | ชุดด่วน 5 ภาพ (เท่ากับเส้น) | ติ๊ก `submit-urgent` · `_u01` … `_u05` | รับ · 5 แถว `data-urgent="true"` | G3 · V8 | P1 | E2E |
| TC-G3-3 | ชุดด่วน 6 ภาพ (สูงกว่าเส้น) | ติ๊ก `submit-urgent` · `_u01` … `_u06` | ปฏิเสธทั้งชุด · 400 `G3_URGENT_LIMIT` · 0 แถว | G3 · V8 | P1 | E2E |
| TC-G3-4 | 6 ภาพแบบปกติถูกรับ | ไม่ติ๊ก · ไฟล์ชุดเดียวกับ TC-G3-3 | รับ · 6 แถว `data-urgent="false"` | G3 · V8 | P2 | E2E |

### 4.4 G4 · ลำดับ 4 : 1 (ตรวจจาก `data-seq` ด้วย `reviewer1`)

เตรียม RU-G4 (TC-G4-1, -2, -4 · reset ครั้งเดียว): reset → `POST /api/test/dispatcher {"paused":true}` → `staff1` ส่งปกติ 10 (`c1_b0_t0_n01` … `_n10` = N1–N10) → `staff1` ส่งด่วน 5 (`c1_b0_t0_u01` … `_u05` = U1–U5) → `staff2` ส่งด่วน 5 (`_u06` … `_u10` = U6–U10) → `{"paused":false}` → รอครบ 20 แถว · **ลำดับที่คาด `data-seq` 1→20:** U1 U2 U3 U4 **N1** U5 U6 U7 U8 **N2** U9 U10 N3 N4 N5 N6 N7 N8 N9 N10

| รหัส | ทดสอบ | ข้อมูลที่ตรวจ | ผลที่คาด | อ้างอิง | P | ระดับ |
|---|---|---|---|---|---|---|
| TC-G4-1 | ด่วนติดกัน 3 → ถัดไปเป็นด่วนได้ | `data-seq` 1–4 | U1 U2 U3 U4 (ด่วนทั้งหมด) | G4 · FR-06 · V9 | P1 | E2E |
| TC-G4-2 | ด่วนติดกัน 4 → ถัดไปต้องเป็นปกติ | `data-seq` 5 และ 10 · ทุกช่วงที่ยังมีปกติรอ | seq 5 = N1 · seq 10 = N2 · ไม่มีด่วนติดกันเกิน 4 ตลอดลำดับ | G4 · FR-06 · V9 | P1 | E2E |
| TC-G4-3 | ไม่มีปกติรอ → ด่วนติดกันกี่รายการก็ได้ | reset · หยุด · ส่งเฉพาะด่วน 5 (`staff1`) + 5 (`staff2`) · เปิด | `data-seq` 1–10 เป็นด่วนทั้งหมด (ติดกัน 10) เรียง U1…U10 | G4 · FR-06 | P1 | E2E |
| TC-G4-4 | ด่วนทุกรายการก่อนปกติรายการที่ 3 · FIFO ในกลุ่ม | `data-seq` ทั้ง 20 แถว | seq(U10) = 12 < seq(N3) = 13 · seq ของ N1 < N2 < … < N10 และ U1 < … < U10 · seq เป็น 1–20 ไม่ซ้ำ ไม่ขาด | G4 · FR-06 · V9 | P1 | E2E |

### 4.5 G5 · ลองซ้ำ 3 ครั้ง (RU-G5: `staff1` ส่งชุดปกติ 4 ไฟล์ 640 × 640 ในชุดเดียวกัน)

| รหัส | ทดสอบ | ข้อมูล (พฤติกรรม mock) | ผลที่คาด | อ้างอิง | P | ระดับ |
|---|---|---|---|---|---|---|
| TC-G5-1 | ล้ม 2 ครั้งแล้วครั้งที่ 3 สำเร็จ | `c5_b0_t0_fail2.jpg` (500 · 500 · 200) | `OK` · `data-attempts="3"` | G5 · FR-07 · FR-18 · V10 | P1 | E2E |
| TC-G5-2 | ผลหลังลองซ้ำใช้กติกาตามปกติ | `c16_b0_t0_fail2.jpg` (500 · 500 · 200) | `WARN` · `data-attempts="3"` | G5 · R1 | P2 | E2E |
| TC-G5-3 | ล้ม 3 ครั้ง → `ERROR` ไม่มีครั้งที่ 4 | `c5_b0_t0_poison.jpg` (500 ทุกครั้ง) | `ERROR` · `data-attempts="3"` · รอเพิ่ม 10 วินาทีแล้วยัง `3` · `nginx_access.log` มีคำขอของรายการนี้ 3 บรรทัด | G5 · FR-07 · NFR-07 · V10 | P1 | E2E |
| TC-G5-4 | รายการอื่นในชุดได้ผลครบ | `c3_b0_t0.jpg` (200) ในชุดเดียวกัน | `OK` · `data-attempts="1"` · ทั้ง 4 แถวได้สถานะสุดท้ายภายใน 60 วินาที | G5 · V10 | P1 | E2E |
| TC-G5-5 | ผู้ส่งงานส่งรายการ `ERROR` ใหม่ได้ | (RU-G5) หลัง TC-G5-3 ส่ง `c5_b0_t0_poison.jpg` เป็นชุดใหม่ | รับ 201 · มีแถวใหม่อีก 1 แถว (รวม 2 แถวชื่อเดียวกัน) · แถวใหม่ `ERROR` `data-attempts="3"` · แถวเดิมไม่เปลี่ยน | G5 · US-23 | P2 | E2E |
| TC-G5-6 | `data-seq` ไม่เปลี่ยนระหว่างลองซ้ำ | อ่าน `data-seq` ของ `c5_b0_t0_fail2.jpg` ขณะ `data-attempts` = 1 และหลังจบ | ค่าเดียวกันทั้งสองครั้ง · seq ของทั้งชุดไม่ซ้ำกัน | G5 · G4 · CONTRACT D7 | P3 | E2E |

### 4.6 G6 · เพดาน 429 (หยุด Dispatcher เพื่อให้รายการค้าง `QUEUED`)

เตรียม RU-G6 (TC-G6-1 – TC-G6-6 รันต่อกันตามลำดับ · reset ครั้งเดียว): reset → `{"paused":true}` → ส่งชุดปกติ `c1_b0_t0_<เลข>.jpg` 30 ภาพ × 6 ชุด (สลับ `staff1`/`staff2` ได้ · P นับทั้งระบบ) → P = 180 · ดู `telemetry-pending` ด้วย `admin1`

| รหัส | ทดสอบ | ข้อมูล | ผลที่คาด | อ้างอิง | P | ระดับ |
|---|---|---|---|---|---|---|
| TC-G6-1 | P + n = 199 (ต่ำกว่าเส้น) | P 180 · ส่งปกติ 19 | รับ 201 · `telemetry-pending` = `199` | G6 · FR-14 · V11 | P1 | E2E |
| TC-G6-2 | P + n = 200 (เท่ากับเส้น) | ต่อจาก TC-G6-1 · ส่งปกติ 1 | รับ 201 · `telemetry-pending` = `200` | G6 · V11 | P1 | E2E |
| TC-G6-3 | P + n = 201 (สูงกว่าเส้น) | ต่อจาก TC-G6-2 · ส่งปกติ 1 ทาง UI และทาง API | API **429** `G6_CAPACITY` · header `Retry-After: 60` · body `retry_after` 60 · `submit-error` แสดงตัวเลข 60 · ไม่มีแถวใหม่ · `telemetry-pending` ยัง `200` | G6 · FR-03 · V11 | P1 | E2E |
| TC-G6-4 | สูตร `Retry-After` ขั้นถัดไป | P 200 · ส่งปกติ 9 (P + n = 209) ทาง API | 429 · `Retry-After: 120` (= max(60, ⌈9 ÷ 8⌉ × 60)) | G6 | P2 | API |
| TC-G6-5 | ชุดด่วนไม่ถูกนับและไม่ถูกปฏิเสธ | P 200 · ส่ง **ด่วน** 5 | รับ 201 · 5 แถว `data-urgent="true"` · `telemetry-pending` ยัง `200` | G6 · G3 · V11 | P1 | E2E |
| TC-G6-6 | คิวว่างแล้วรับใหม่ | ต่อจาก TC-G6-5 · `{"paused":false}` · รอจน `telemetry-pending` = 0 · ส่งปกติ 1 | รับ 201 | G6 | P3 | E2E |
| TC-G6-7 | ตาราง `Retry-After` ระดับฟังก์ชัน | `g6Check(P, n, urgent)` ด้วย P + n = 200 · 201 · 208 · 209 · 216 · 217 และ urgent = true P + n = 300 | รับ · 60 · 60 · 120 · 120 · 180 · รับ | G6 | P2 | UNIT |

### 4.7 G8 · การแก้ผล (แต่ละ TC: reset → `staff1` ส่ง `c5_b0_t0.jpg` → `OK` · `reviewer1` แก้เป็น `WARN` ทาง `override-open` → `override-status` → `override-reason` → `override-submit`)

| รหัส | ทดสอบ | เหตุผลที่พิมพ์ (ความยาวหลัง trim) | ผลที่คาด | อ้างอิง | P | ระดับ |
|---|---|---|---|---|---|---|
| TC-G8-1 | ต่ำกว่าเส้น | `abcdefghi` (9) | ปฏิเสธ · `override-error` แสดง · `data-status` ยัง `OK` · API 400 `G8_REASON_SHORT` | G8 · FR-11 · V12 | P1 | E2E |
| TC-G8-2 | เท่ากับเส้น | `abcdefghij` (10) | รับ · `data-status="WARN"` · `data-original-status="OK"` | G8 · FR-11 · V12 | P1 | E2E |
| TC-G8-3 | สูงกว่าเส้น | `abcdefghijk` (11) | รับ · `data-status="WARN"` · `data-original-status="OK"` | G8 · V12 | P1 | E2E |
| TC-G8-4 | ช่องว่างหัวท้ายไม่นับ | `␠␠abcdefghi␠␠` (9 · ␠ = ช่องว่าง) | ปฏิเสธ · สถานะไม่เปลี่ยน | G8 | P2 | E2E |
| TC-G8-5 | ภาษาไทย 9 code point | `ภาพนับผิด` (9) | ปฏิเสธ | G8 | P2 | E2E |
| TC-G8-6 | ภาษาไทย 10 code point | `นับผิดครับ` (10) | รับ | G8 | P2 | E2E |
| TC-G8-7 | ภาษาไทย 11 code point | `ภาพนับรถผิด` (11) | รับ | G8 | P3 | E2E |
| TC-G8-8 | ผู้ไม่มีสิทธิ์แก้ไม่ได้ | ล็อกอิน `staff1` และ `admin1` · หา `override-open` · ยิง `POST /api/items/:id/override` (เหตุผล 10 ตัว) | ไม่มี `override-open` ใน DOM ของ `staff1` · `admin1` เปิด `/results` ไม่ได้ · API 403 ทั้งสองบัญชี · สถานะไม่เปลี่ยน | G8 · G12 · FR-02 · V12 | P1 | E2E |
| TC-G8-9 | แก้ซ้ำแล้วสถานะเดิมยังอยู่ · มีประวัติ | (RU-G8-9 · มีรายการที่แก้ `OK` → `WARN` แล้ว 1 ครั้ง) แก้อีกครั้ง `WARN` → `ALERT` เหตุผล `abcdefghij` | `data-status="ALERT"` · `data-original-status` ยัง `OK` · `GET /api/items` ฟิลด์ `override` = `{old_status:"WARN", new_status:"ALERT", by:"reviewer1", at:<ISO>}` · ตาราง `overrides` มี 2 แถว | G8 · FR-11 · NFR-06 · V12 | P2 | E2E |
| TC-G8-10 | แก้รายการที่ยังไม่มีสถานะสุดท้ายไม่ได้ | หยุด Dispatcher · ส่ง `c5_b0_t0.jpg` (ค้าง `QUEUED`) · `reviewer1` ดูแถว · ยิง API override | `override-open` disabled · API 400 `NOT_FINAL` · `data-status` ยัง `QUEUED` | G8 · FR-11 · CONTRACT D9 | P3 | E2E |

### 4.8 G9 · G10 · G11 · รายงานรายวัน (`reviewer1` หน้า `/report` วันนี้)

ไฟล์ 640 × 640: `c5_b0_t0_<เลข>.jpg` → `OK` · `c16_b0_t0_<เลข>.jpg` → `WARN` · `c31_b0_t0_<เลข>.jpg` → `ALERT` · `c5_b0_t0_<เลข>.jpg` ขนาด 640 × 319 → `INVALID` · `c5_b0_t0_poison_<เลข>.jpg` → `ERROR` · ชุดละ ≤ 30 ภาพ · รอทุกแถวได้สถานะสุดท้ายก่อนเปิดรายงาน

การ reset: TC-G10-1 · TC-G10-3 · TC-G9-3 … TC-G9-6 · TC-G9-8 เป็น RU เดี่ยว (reset ก่อนแต่ละข้อ เพราะใช้ข้อมูล U1 คนละชุด) · TC-G10-2 · TC-G9-1 · TC-G11-1 · TC-G9-2 · TC-G11-2 อยู่ใน RU-REP-U2 (reset ครั้งเดียว ตามลำดับนี้ · หัวข้อ 2.2)

| รหัส | ทดสอบ | ข้อมูล | ผลที่คาดของ `report-row` | อ้างอิง | P | ระดับ |
|---|---|---|---|---|---|---|
| TC-G10-1 | อัตราปกติต่ำกว่าเกณฑ์ 0.1 | `staff1` (U1): OK 51 · WARN 22 (ชุด 30 + 30 + 13) → 51 ÷ 73 = 69.86… | U1: `data-ok-rate="69.9"` · `data-alert="red"` · `data-total="73"` | G10 · G9 · FR-12 · V13 | P1 | E2E |
| TC-G10-2 | อัตราปกติเท่ากับเกณฑ์ | `staff2` (U2): OK 7 · WARN 3 · INVALID 2 · ERROR 1 (1 ชุด 13 ภาพ) → 7 ÷ 10 | U2: `data-ok-rate="70.0"` · `data-alert="none"` · `data-total="13"` | G10 · G9 · V13 | P1 | E2E |
| TC-G10-3 | อัตราปกติสูงกว่าเกณฑ์ 0.1 | `staff1` (U1): OK 47 · WARN 20 (30 + 30 + 7) → 47 ÷ 67 = 70.149… | U1: `data-ok-rate="70.1"` · `data-alert="none"` · `data-total="67"` | G10 · V13 | P1 | E2E |
| TC-G9-1 | ไม่นับ `INVALID` และ `ERROR` ในตัวหาร | (RU-REP-U2) ข้อมูลเดียวกับ TC-G10-2 | U2: `data-n-ok="7"` `data-n-warn="3"` `data-n-alert="0"` `data-n-invalid="2"` `data-n-error="1"` · `data-ok-rate="70.0"` (ไม่ใช่ 53.8) | G9 · V13 | P1 | E2E |
| TC-G9-2 | ใช้สถานะหลังแก้ผล | (RU-REP-U2 · หลัง TC-G11-1) · `reviewer1` แก้ 1 รายการ `OK` → `WARN` (เหตุผล 10 ตัว) · เปิด `/report` ใหม่ | U2: `data-n-ok="6"` `data-n-warn="4"` · `data-ok-rate="60.0"` · `data-alert="red"` · `data-total="13"` | G9 · G8 · V13 | P1 | E2E |
| TC-G9-3 | ตัวหาร 0 (ไม่มีรายการ) | reset · ไม่ส่งอะไร | `report-row` 2 แถว (`U1` แล้ว `U2`) · ทั้งคู่ `data-ok-rate="NA"` · `data-alert="none"` · `data-total="0"` | G9 · CONTRACT D14 | P2 | E2E |
| TC-G9-4 | ตัวหาร 0 (มีแต่ `INVALID`) | U1: INVALID 2 | U1: `data-ok-rate="NA"` · `data-alert="none"` · `data-total="2"` · `data-n-invalid="2"` | G9 | P2 | E2E |
| TC-G9-5 | ปัดครึ่งขึ้น | U1: OK 1 · WARN 15 → 6.25 | U1: `data-ok-rate="6.3"` · `data-alert="red"` | G9 | P2 | E2E |
| TC-G9-6 | ทศนิยมไม่รู้จบ | U1: OK 2 · ALERT 1 → 66.666… | U1: `data-ok-rate="66.7"` · `data-alert="red"` · `data-n-alert="1"` | G9 | P3 | E2E |
| TC-G9-7 | วันตามเวลา Asia/Bangkok | ฟังก์ชัน `bangkokDate`: `2026-12-20T16:59:59.999Z` · `2026-12-20T17:00:00.000Z` · และ `g9OkRate` กับ 51/73 · 7/10 · 47/67 · 0/0 | `2026-12-20` · `2026-12-21` · `69.9` · `70.0` · `70.1` · `NA` | G9 · G10 | P2 | UNIT |
| TC-G9-8 | วันที่เริ่มต้นและการเลือกวัน | ส่ง OK 1 ภาพ (U1) · เปิด `/report` · แล้วเลือก `report-date` = เมื่อวาน (Asia/Bangkok) | ค่าเริ่ม `report-date` = วันนี้ตาม Asia/Bangkok (`YYYY-MM-DD`) · U1 `data-total="1"` · เมื่อเลือกเมื่อวาน: ทั้ง 2 แถว `data-total="0"` `data-ok-rate="NA"` | FR-12 · G9 · US-26 | P2 | E2E |
| TC-G11-1 | CSV คอลัมน์และตัวเลข | (RU-REP-U2 · ก่อนแก้ผล) ข้อมูลเดียวกับ TC-G10-2 · กด `report-export-csv` | ไฟล์ดาวน์โหลดได้ · บรรทัดแรกตรงตัวอักษร `date,unit,total,ok,warn,alert,invalid,error,ok_rate` · 2 บรรทัดข้อมูล `U1` แล้ว `U2` · `D,U2,13,7,3,0,2,1,70.0` · ทุกค่าตรงกับ `data-*` ของ `report-row` เดียวกัน | G11 · FR-13 · V13 | P1 | E2E |
| TC-G11-2 | CSV ใช้สถานะหลังแก้ผล | (RU-REP-U2) หลัง TC-G9-2 · กด `report-export-csv` อีกครั้ง | บรรทัด U2 = `D,U2,13,6,4,0,2,1,60.0` · ตรงกับ `report-row` | G11 · G9 · FR-13 | P2 | E2E |

### 4.9 G12 · สิทธิ์ และการเข้าสู่ระบบ

| รหัส | ทดสอบ | ข้อมูล / ขั้นตอน | ผลที่คาด | อ้างอิง | P | ระดับ |
|---|---|---|---|---|---|---|
| TC-AUTH-1 | รหัสผ่านผิดเข้าไม่ได้ | `staff1` / `wrong-pass` | `login-error` แสดงข้อความไทย · ยังอยู่ `/login` · ไม่มี cookie `rc_session` · API 401 `BAD_CREDENTIALS` | FR-01 · V1 | P1 | E2E |
| TC-AUTH-2 | ล็อกอินครบ 4 บัญชี | `staff1` `staff2` `reviewer1` `admin1` / `Hw-test-pass` | สำเร็จทุกบัญชี · ไปหน้าแรกของบทบาท (`/submit` · `/submit` · `/results` · `/telemetry`) | FR-01 · V1 | P1 | E2E |
| TC-AUTH-3 | ออกจากระบบ | `staff1` ล็อกอิน → `POST /api/logout` (หรือ `nav-logout`) → เปิด `/results` | ถูกพาไป `/login` · `GET /api/me` 401 | FR-01 · FR-02 | P3 | E2E |
| TC-G12-1 | ผู้ส่งงานเห็นเฉพาะเขตตัวเอง | `staff1` ส่ง `c1_b0_t0_s1.jpg` · `staff2` ส่ง `c1_b0_t0_s2.jpg` · `staff2` เปิด `/results` และ `GET /api/items` | ทุกแถว `data-unit="U2"` · ไม่มี `c1_b0_t0_s1.jpg` ทั้งใน DOM และใน JSON ของ API | G12 · FR-10 · V14 | P1 | E2E |
| TC-G12-2 | ผู้ตรวจทานเห็นทุกเขต | (RU-G12) ข้อมูลเดียวกับ TC-G12-1 · `reviewer1` เปิด `/results` | เห็น 2 แถว (`U1` และ `U2`) · มีปุ่ม `override-open` | G12 · FR-10 | P1 | E2E |
| TC-G12-3 | ผู้ดูแลระบบส่งงานไม่ได้ | `admin1` เปิด `/submit` · ยิง `POST /api/batches` 1 ไฟล์ | หน้า 403 (หรือพากลับ `/login`) · API 403 · `reviewer1` ไม่เห็นแถวใหม่ | G12 · FR-02 · V14 | P1 | E2E |
| TC-G12-4 | ผู้ดูแลระบบแก้ผลไม่ได้ | `staff1` ส่ง `c5_b0_t0.jpg` → `OK` · `admin1` ยิง `POST /api/items/:id/override` ของรายการ `OK` | 403 · สถานะไม่เปลี่ยน | G12 · V14 | P1 | API |
| TC-G12-5 | ผู้ส่งงานเปิดหน้าสถานะระบบไม่ได้ | `staff1` เปิด `/telemetry` · `GET /api/telemetry` | หน้า 403 (หรือพากลับ `/login`) · API 403 · ไม่มี `telemetry-pending` ใน DOM | G12 · FR-14 · V14 | P1 | E2E |
| TC-G12-6 | ผู้ส่งงานเปิดรายงานไม่ได้ | `staff1` เปิด `/report` · `GET /api/report` · `GET /api/report.csv` | 403 ทั้งหน้าและ API | G12 · FR-12 | P2 | E2E |
| TC-G12-7 | ไม่ได้ล็อกอิน | เปิด `/submit` `/results` `/report` `/telemetry` โดยไม่มี cookie · `GET /api/items` | หน้า → พาไป `/login` · API 401 `UNAUTHENTICATED` | G12 · FR-02 | P2 | E2E |
| TC-G12-8 | ผู้ตรวจทานส่งงานไม่ได้ · ผู้ดูแลดูผลไม่ได้ | `reviewer1` ยิง `POST /api/batches` · `admin1` ยิง `GET /api/items` และเปิด `/results` | 403 ทุกคำขอ | G12 · FR-02 | P2 | API |

### 4.10 ระบบ · หน้าผล · Outbox · API ทดสอบ · ความปลอดภัย

| รหัส | ทดสอบ | ข้อมูล / ขั้นตอน | ผลที่คาด | อ้างอิง | P | ระดับ |
|---|---|---|---|---|---|---|
| TC-SYS-1 | เปิดระบบใน clone สะอาด | `git clone` → `cd hw/app && cp .env.example .env && docker compose up -d --build` → poll `GET /api/health` ทุก 5 วินาที | 200 `{"status":"ok"}` ภายใน **600 วินาที** นับจากคำสั่งที่ 3 จบ · ไม่แก้ไฟล์ใด | FR-16 · NFR-05 · V1 | P1 | SYS |
| TC-SYS-2 | ชื่อ service และพอร์ต | `docker compose config --services` · `docker compose ps` | มีครบ `web` `db` `nginx` `mock-ai-0` `mock-ai-1` · web ฟังที่ `3430` · `.env.example` มี `AI_MODE=mock` `ENABLE_TEST_API=1` `TEST_KEY=hw-test-key` `BUG_MODE=0` `MOCK_DELAY_MS=200` | NFR-05 · FR-18 | P2 | SYS |
| TC-BLD-1 | `build-stamp` ทุกหน้า | เปิด `/login` `/submit` `/results` `/report` `/telemetry` และหน้า 403 | ทุกหน้ามี `build-stamp` ท้ายหน้า · ข้อความมี `STUDENT_TAG` (`hw-12a-…`) · `mock` · commit 7 ตัวฐาน 16 · เวลา UTC `YYYY-MM-DDTHH:MM:SSZ` ห่างจากเวลาเครื่องทดสอบ ≤ 5 วินาที | FR-15 | P2 | E2E |
| TC-RES-1 | หน้าผลไม่แบ่งหน้า ≥ 300 แถว · ใหม่อยู่บน | `staff1` ส่ง 10 ชุด × 30 ภาพ (`c1_b0_t0_b<ชุด>_<เลข>.jpg`) | `/results` มี `result-row` **300** แถวในหน้าเดียว (ไม่มีปุ่มเปลี่ยนหน้า) · แถวบนสุดเป็นของชุดที่ 10 · แถวล่างสุดเป็นของชุดที่ 1 | FR-10 · NFR-08 | P2 | E2E |
| TC-RES-2 | หน้าผลอัปเดตเองทุก 1 วินาที | เปิด `/results` ค้างไว้ (ไม่ reload) · อีกแท็บส่ง `c16_b0_t0.jpg` | แถวใหม่ปรากฏและเปลี่ยนเป็น `WARN` เองภายใน 5 วินาที โดยไม่ reload หน้า | FR-10 · NFR-08 · US-25 | P2 | E2E |
| TC-RES-3 | แอตทริบิวต์ของ `result-row` | ส่ง `c12_b1_t3_a.jpg` (ปกติ) | มีครบ `data-item="c12_b1_t3_a.jpg"` `data-unit` `data-urgent` `data-status` `data-original-status` `data-seq` `data-attempts` `data-upstream` `data-request-id` ตามรูปแบบ "ทุกแถวมาตรฐาน" · ก่อนถูกหยิบ (Dispatcher หยุด) `data-seq=""` `data-attempts="0"` `data-original-status=""` | FR-10 · FR-07 | P2 | E2E |
| TC-TAPI-1 | API ทดสอบต้องมี key | `POST /api/test/reset` ไม่มี header · header ผิด (`X-Test-Key: wrong`) · header ถูก | 403 · 403 · 200 `{"ok":true}` | FR-17 · NFR-04 | P2 | API |
| TC-TAPI-2 | reset ล้างข้อมูล คงบัญชี และเริ่ม seq ใหม่ | ส่ง 3 ภาพ → reset → ส่ง 1 ภาพ (ไม่ล็อกอินใหม่ ถ้า session ยังอยู่) | หลัง reset ไม่มีแถวเดิม · ล็อกอินยังได้ · แถวใหม่ `data-seq="1"` · Dispatcher ทำงาน (ได้สถานะสุดท้าย) | FR-17 · FR-06 | P2 | E2E |
| TC-OUT-1 | คิวไม่หายเมื่อ web รีสตาร์ต | หยุด Dispatcher → ส่งปกติ 5 → `docker compose restart web` → รอ health 200 → `{"paused":false}` | หลังรีสตาร์ตยังมี 5 แถว `QUEUED` · หลังเปิดได้สถานะสุดท้ายครบ 5 · `data-attempts` ≤ 3 · ไม่มีแถวค้าง `PROCESSING` | FR-05 · NFR-07 | P2 | SYS |
| TC-SEC-1 | NGINX ปฏิเสธคำขอที่ไม่มี/ผิด API key | จากใน container `web`: `POST http://nginx:8080/predict` (หรือที่อยู่ตาม `AI_URL`) ด้วย `file` = `c1_b0_t0.jpg` แบบไม่มี `Authorization` · Bearer ผิด · Bearer ถูก (อ่านจาก env ใน container ไม่พิมพ์ค่า) | **401** · **401** · 200 พร้อม `X-Request-Id` และ `X-Upstream` | FR-07 · NFR-04 · US-21 | P2 | SYS |
| TC-SEC-2 | ไม่มีความลับใน repository | `git ls-files` หา `.env` (ไม่ใช่ `.env.example`) · grep `Bearer [A-Za-z0-9]{16,}` · `sk-` · `hf_` · `password=` ในไฟล์ที่ track | **0** รายการ | NFR-04 | P2 | SYS |
| TC-NGX-1 | `request_id` ตรงกับล็อก NGINX 1 : 1 | ส่ง 10 ภาพ · อ่าน `data-request-id` ทั้ง 10 · อ่าน `hw/app/logs/nginx_access.log` | ทุก `data-request-id` พบในล็อก 1 ครั้ง · บรรทัดมี 9 ช่องคั่นด้วย `|` · ช่องสุดท้าย = `STUDENT_TAG` · `$upstream_addr` เป็น `127.0.0.1:8101` หรือ `127.0.0.1:8201` | FR-07 · NFR-06 | P2 | SYS |
| TC-LB-1 | กระจายงาน 2 upstream | `staff1` ส่ง 30 ภาพ `c1_b0_t0_01` … `_30` · `admin1` เปิด `/telemetry` | `upstream-row` 2 แถว (`127.0.0.1:8101` · `127.0.0.1:8201`) `data-count` > 0 ทั้งคู่ · ผลรวม `data-count` = 30 · `data-state="up"` ทั้งคู่ · `nginx_access.log` มีทั้ง 2 ที่อยู่ | FR-14 · FR-18 · V15 | P1 | E2E |
| TC-FO-1 | Failover เมื่อ mock ตัวหนึ่งหยุด | `docker compose stop mock-ai-1` → รอ 10 วินาที → ส่ง 20 ภาพ `c1_b0_t0_f01` … `_f20` → หลังจบ `docker compose start mock-ai-1` | ทั้ง 20 แถวได้สถานะสุดท้าย `OK` (ไม่มี `ERROR`) ภายใน 60 วินาที · `upstream-row` ของ `127.0.0.1:8201` เป็น `data-state="down"` | NFR-03 · FR-14 · FR-18 · V16 | P1 | SYS |
| TC-TEL-1 | `telemetry-pending` นับเฉพาะงานปกติ | หยุด Dispatcher → ส่งปกติ 12 + ด่วน 3 → `admin1` เปิด `/telemetry` | `telemetry-pending` = `12` (ข้อความเป็นตัวเลขล้วน) · หลังเปิด Dispatcher และรอ → `0` | FR-14 · G6 | P2 | E2E |
| TC-FLT-1 | ตัวกรองสถานะในหน้าผล | ส่ง `c5_b0_t0` `c16_b0_t0` `c31_b0_t0` (640 × 640) · เลือกตัวกรอง `ALERT` แล้วกลับเป็นทั้งหมด | ค่าเริ่มแสดง 3 แถว · กรองแล้วเห็นเฉพาะแถว `ALERT` 1 แถว · กลับมาครบ 3 แถว | FR-23 · US-28 | P3 | E2E |

### 4.11 BUG_MODE และสคริปต์ AI (CPU)

| รหัส | ทดสอบ | ข้อมูล / ขั้นตอน | ผลที่คาด | อ้างอิง | P | ระดับ |
|---|---|---|---|---|---|---|
| TC-BUG-1 | `BUG_MODE=1` ทำให้กติกาผิด ≥ 3 ข้อ | รันแยกจากรอบ A ตามหัวข้อ 2.1 · **รอบ B:** `BUG_MODE=1` → `docker compose up -d --build web` → รัน TC ระดับ `E2E`/`API` ทั้งหมดของรอบ A ตามลำดับ RU (BUG-HUNT) **ก่อน** เปิด `BUGS-SECRET.md` · เก็บผลใน `hw/test/evidence/bughunt/` · **รอบ C:** `BUG_MODE=0` → rebuild `web` → รันซ้ำเฉพาะ TC ที่ล้มในรอบ B | รอบ B: TC ที่ล้มครอบคลุม **≥ 3 กติกาที่ต่างกัน** ในกลุ่ม R1–R4 · G3–G6 (การล้มในรอบ B คือผลที่คาด ไม่นับเป็นผลไม่ผ่านของ TC เหล่านั้น) · รอบ C: TC เหล่านั้นผ่าน **100%** | FR-19 · NFR-09 · V17 | P1 | SYS |
| TC-AI-1 | ตารางแปลงคลาส | อ่าน `hw/results/train/class-map.json` (สร้างด้วย `train.py class-map`) | `car` ← 5 · `bus` ← 1 3 4 7 · `truck` ← 2 6 8 9 10 11 12 · ครบ 12 เลขไม่ซ้ำ · เลขคลาสตอนเทรน car 0 · bus 1 · truck 2 | FR-20 · NFR-10 | P2 | SCR |
| TC-AI-2 | สคริปต์เทรนไม่ใช้ split `test` | `python3 hw/app/ai/train/train.py selftest` และ `smoke` (stub engine · CPU) · ตรวจรายการ split ที่โหลด | selftest/smoke จบด้วยรหัส 0 · โหลดเฉพาะ `train` (2,634) และ `validation` (458) · ไม่มีการอ่าน split `test` หรือ `hidden_eval/` | FR-20 · NFR-10 | P2 | SCR |
| TC-AI-3 | ตัวชี้วัดคำนวณตรงตัวอย่างโจทย์ | ป้อนตัวอย่าง 4 ภาพใน `PROBLEM.md` §6 ให้ฟังก์ชันวัดผลของ `hw/app/ai/eval/` · เพิ่มกรณี `answer` = `null` 1 บรรทัด | 4 ภาพ: `status_agreement` = **50.0** · `wape_car` = **7.5** · `wape_bus` = **0.0** · `wape_truck` = **9.1** · บรรทัด `null` นับเป็นสถานะไม่ตรงและใช้ 0 ทุกคลาสใน WAPE | FR-21 · NFR-02 | P2 | SCR |
| TC-AI-4 | สัญญา `POST /predict` ของ serve | รัน `serve.py` บน CPU ด้วย engine ทดสอบ (หรือ `test_*.py` ของ B10) · ส่งภาพ 640 × 640 แบบมี Bearer ถูก และไม่มี Bearer | มี Bearer: 200 `{"tag","model","raw":{"boxes","conf_threshold","imgsz"}}` · `boxes[].cls` ∈ {`car`,`bus`,`truck`} · ไม่มี Bearer: 401 | FR-21 · NFR-04 | P2 | SCR |
| TC-AI-5 | เกณฑ์ผ่านของ loadgen ที่ค่าขอบ | ป้อน `loadgen_raw.jsonl` สังเคราะห์ให้ `summarize`: (ก) 100 คำขอสำเร็จ p95 = 500 ms · (ข) p95 = 501 ms · (ค) 1,000 คำขอ error 9 (0.9%) · (ง) error 10 (1.0%) | (ก) ผ่าน · (ข) ไม่ผ่าน · (ค) ผ่าน · (ง) ไม่ผ่าน · p95 แบบ nearest-rank · ไม่รวมช่วง warm-up | FR-22 · NFR-01 | P2 | SCR |

**จำนวน Test Case ทั้งหมด: 119 ข้อ** (P1 = 57 · P2 = 47 · P3 = 15) · Test Case ขั้นต่ำของโจทย์ครบ 17 ข้อในหัวข้อ 4.1 · ระดับ E2E 97 · SYS 8 · API 5 · SCR 5 · UNIT 4 · รอบ A รัน 118 ข้อ (P1 = 56) · TC-BUG-1 รันในรอบ B + C (หัวข้อ 2.1)

---

## 5. ตาราง V1–V17 (ชุดทดสอบของผู้สอน) → Test Case

| V | สิ่งที่ตรวจ | Test Case |
|---|---|---|
| V1 | เปิดระบบ · health · ล็อกอิน 4 บัญชี · รหัสผิด · รายการปกติได้ `OK` | TC-SYS-1 · TC-AUTH-1 · TC-AUTH-2 · TC-R1-1 |
| V2 | R1 ค่าขอบ | TC-R1-1 … TC-R1-6 |
| V3 | R2 ค่าขอบ | TC-R2-1 … TC-R2-3 |
| V4 | R3 ค่าขอบ | TC-R3-1 … TC-R3-3 |
| V5 | R4 ค่าขอบ | TC-R4-1 … TC-R4-3 |
| V6 | G7 | TC-PRI-1 · TC-R3-2 |
| V7 | G1 · G2 | TC-G1-1 · TC-G1-4 · TC-G1-5 · TC-G2-2 · TC-G2-3 · TC-G2-4 |
| V8 | G3 | TC-G3-2 · TC-G3-3 · TC-G3-4 |
| V9 | G4 | TC-G4-1 · TC-G4-2 · TC-G4-4 |
| V10 | G5 | TC-G5-1 · TC-G5-3 · TC-G5-4 |
| V11 | G6 | TC-G6-1 · TC-G6-2 · TC-G6-3 · TC-G6-5 |
| V12 | G8 | TC-G8-1 · TC-G8-2 · TC-G8-3 · TC-G8-8 |
| V13 | G9 · G10 · G11 | TC-G10-1 · TC-G10-2 · TC-G10-3 · TC-G9-1 · TC-G9-2 · TC-G11-1 |
| V14 | G12 | TC-G12-1 · TC-G12-3 · TC-G12-4 · TC-G12-5 |
| V15 | 2 upstream | TC-LB-1 |
| V16 | Failover | TC-FO-1 |
| V17 | BUG_MODE | TC-BUG-1 |

---

## 6. Traceability

### 6.1 Functional Requirement → Test Case (FR-01 – FR-23 ครบ 23 ข้อ)

| FR | เรื่อง | Test Case |
|---|---|---|
| FR-01 | ล็อกอิน 4 บัญชี · รหัสผิด · ออกจากระบบ | TC-AUTH-1 · TC-AUTH-2 · TC-AUTH-3 |
| FR-02 | ควบคุมสิทธิ์ทุกหน้าและ API | TC-G12-1 … TC-G12-8 · TC-G8-8 · TC-AUTH-3 |
| FR-03 | ส่งชุดและตรวจ G1 G3 G2 G6 ปฏิเสธทั้งชุด | TC-SUB-1 · TC-G1-1 … TC-G1-5 · TC-G2-1 … TC-G2-7 · TC-G3-1 … TC-G3-4 · TC-G6-3 |
| FR-04 | อ่านขนาดจาก header ภาพจริง | TC-R4-1 … TC-R4-6 · TC-PRI-1 · TC-PRI-2 |
| FR-05 | Outbox ใน PostgreSQL ไม่หายเมื่อรีสตาร์ต | TC-OUT-1 · TC-SUB-1 |
| FR-06 | Dispatcher ตาม G4 · `seq` · หยุด/เปิด | TC-G4-1 … TC-G4-4 · TC-TAPI-2 · TC-G5-6 |
| FR-07 | ส่ง `POST /predict` + Bearer + `X-Attempt` · บันทึก `X-Request-Id` `X-Upstream` · ลองซ้ำ | TC-G5-1 · TC-G5-3 · TC-SEC-1 · TC-NGX-1 · TC-RES-3 |
| FR-08 | นับ `answer` จาก `raw.boxes` ตาม `conf_threshold` | TC-ANS-1 · TC-ANS-2 · TC-ANS-3 · TC-MOCK-1 |
| FR-09 | ตัดสินสถานะ R1–R4 + G7 · เก็บ `original_status` | TC-R1-1 … TC-R1-6 · TC-R2-1 … TC-R2-5 · TC-R3-1 … TC-R3-4 · TC-R4-1 … TC-R4-3 · TC-PRI-1 |
| FR-10 | หน้า `/results` ไม่แบ่งหน้า · ใหม่อยู่บน · `data-*` · โหลดซ้ำ 1 วินาที | TC-RES-1 · TC-RES-2 · TC-RES-3 · TC-G12-1 · TC-G12-2 |
| FR-11 | แก้ผลตาม G8 · เก็บประวัติ | TC-G8-1 … TC-G8-10 |
| FR-12 | รายงานรายวันแยกเขต · G9 · G10 | TC-G10-1 … TC-G10-3 · TC-G9-1 … TC-G9-8 |
| FR-13 | CSV ตาม G11 | TC-G11-1 · TC-G11-2 |
| FR-14 | `/telemetry` · `telemetry-pending` · `upstream-row` | TC-TEL-1 · TC-LB-1 · TC-FO-1 · TC-G6-1 |
| FR-15 | `build-stamp` ทุกหน้า | TC-BLD-1 |
| FR-16 | `GET /api/health` | TC-SYS-1 |
| FR-17 | API ทดสอบ reset · dispatcher | TC-TAPI-1 · TC-TAPI-2 · TC-G4-1 |
| FR-18 | mock-ai · ชื่อไฟล์ · `poison` · `fail2` · หลัง NGINX | TC-MOCK-1 … TC-MOCK-3 · TC-G5-1 … TC-G5-3 · TC-LB-1 · TC-FO-1 · TC-SYS-2 |
| FR-19 | `BUG_MODE` | TC-BUG-1 |
| FR-20 | สคริปต์เทรน 3 คลาส · ไม่ใช้ split `test` | TC-AI-1 · TC-AI-2 |
| FR-21 | serve + สคริปต์วัดผล | TC-AI-3 · TC-AI-4 |
| FR-22 | loadgen · summary | TC-AI-5 |
| FR-23 | ตัวกรองสถานะ | TC-FLT-1 |

### 6.2 Business Rule → Test Case (R1–R4 · G1–G12 ครบ 16 ข้อ)

| BR | ค่าขอบ ต่ำกว่า · เท่ากับ · สูงกว่า | Test Case |
|---|---|---|
| R1 | T 15 · 16 · 17 และ 30 · 31 · 32 | TC-R1-1 … TC-R1-6 · TC-R2-4 |
| R2 | 30% · 40% · 50% (+ T = 0 · T = 1) | TC-R2-1 … TC-R2-5 |
| R3 | `truck` 7 · 8 · 9 (+ T < 16) | TC-R3-1 … TC-R3-4 |
| R4 | ด้านสั้น 319 · 320 · 321 (+ แนวตั้ง · PNG · อ่านไม่ได้) | TC-R4-1 … TC-R4-6 |
| G1 | 0 · 1 · 2 และ 29 · 30 · 31 | TC-G1-1 … TC-G1-5 |
| G2 | 5,242,879 · 5,242,880 · 5,242,881 ไบต์ · ชนิดไฟล์ | TC-G2-1 … TC-G2-7 · TC-MOCK-3 · TC-R4-5 |
| G3 | ด่วน 4 · 5 · 6 (+ ปกติ 6) | TC-G3-1 … TC-G3-4 · TC-G6-5 |
| G4 | ด่วนติดกัน 3 · 4 · ไม่มีปกติรอ | TC-G4-1 … TC-G4-4 · TC-G5-6 |
| G5 | ล้ม 2 แล้วสำเร็จ · ล้ม 3 · attempts ≤ 3 | TC-G5-1 … TC-G5-6 |
| G6 | P + n 199 · 200 · 201 (+ 209 · ด่วน) | TC-G6-1 … TC-G6-7 · TC-TEL-1 |
| G7 | `INVALID` > `ALERT` > `WARN` > `OK` | TC-PRI-1 · TC-PRI-2 · TC-R3-2 · TC-R3-4 · TC-R3-1 |
| G8 | เหตุผล 9 · 10 · 11 (+ trim · ไทย · สิทธิ์ · ประวัติ) | TC-G8-1 … TC-G8-10 · TC-G9-2 |
| G9 | ตัวหาร 0 · ปัดครึ่งขึ้น · ไม่นับ INVALID/ERROR · หลังแก้ผล · วันไทย | TC-G9-1 … TC-G9-8 |
| G10 | 69.9 · 70.0 · 70.1 | TC-G10-1 · TC-G10-2 · TC-G10-3 · TC-G9-2 |
| G11 | คอลัมน์และตัวเลข CSV | TC-G11-1 · TC-G11-2 |
| G12 | สิทธิ์ 3 บทบาท | TC-G12-1 … TC-G12-8 · TC-G8-8 |

### 6.3 Non-Functional Requirement → Test Case

| NFR | Test Case | หมายเหตุ |
|---|---|---|
| NFR-01 SLO | TC-AI-5 | ตรรกะเกณฑ์ผ่านบน CPU · ค่าจริงวัดบน GPU (ระยะ C) |
| NFR-02 คุณภาพโมเดล | TC-AI-3 | สูตรตัวชี้วัด · ค่าบนชุดวัดผลลับผู้สอนวัด |
| NFR-03 Failover | TC-FO-1 | โหมดจำลอง · GPU วัดด้วย `failover_timeline.json` |
| NFR-04 Security | TC-SEC-1 · TC-SEC-2 · TC-TAPI-1 · TC-G12-* · TC-AI-4 | |
| NFR-05 การเปิดระบบ | TC-SYS-1 · TC-SYS-2 · TC-G1-4 | 600 วินาที · 30 ภาพใน 60 วินาที |
| NFR-06 Traceability | TC-NGX-1 · TC-G8-9 | |
| NFR-07 ความถูกต้องของข้อมูล | TC-OUT-1 · TC-G1-5 · TC-G2-3 · TC-G5-3 | ชุดที่ปฏิเสธ 0 แถว · attempts ≤ 3 |
| NFR-08 ภาษาและเวลา | TC-SUB-1 · TC-RES-1 · TC-RES-2 · TC-G9-7 · TC-G9-8 | |
| NFR-09 Testability | TC-ANS-2 · TC-ANS-3 · TC-BUG-1 | |
| NFR-10 การเทรน | TC-AI-1 · TC-AI-2 | |

### 6.4 User Story (Must) → Test Case

| US | Test Case |
|---|---|
| US-01 | TC-SUB-1 · TC-G1-1 … TC-G1-5 |
| US-02 | TC-G2-1 … TC-G2-7 |
| US-03 | TC-G3-1 … TC-G3-4 |
| US-04 | TC-G4-1 … TC-G4-4 |
| US-05 | TC-MOCK-1 · TC-MOCK-2 · TC-ANS-1 … TC-ANS-3 · TC-AI-1 |
| US-06 | TC-R1-1 … TC-R1-6 |
| US-07 | TC-R2-1 … TC-R2-5 |
| US-08 | TC-R3-1 … TC-R3-4 |
| US-09 | TC-R4-1 … TC-R4-6 |
| US-10 | TC-PRI-1 · TC-PRI-2 · TC-R3-4 |
| US-11 | TC-G8-1 … TC-G8-10 |
| US-12 | TC-G9-1 … TC-G9-8 |
| US-13 | TC-G10-1 … TC-G10-3 |
| US-14 | TC-G11-1 · TC-G11-2 |
| US-15 | TC-G12-1 · TC-G12-5 · TC-G12-6 |
| US-16 | TC-G12-2 |
| US-17 | TC-G12-3 · TC-G12-4 · TC-G12-8 · TC-TEL-1 |
| US-18 | TC-G6-1 … TC-G6-7 |
| US-19 | TC-G1-4 · TC-AI-5 |
| US-20 | TC-AI-1 … TC-AI-3 · TC-BUG-1 |
| US-21 | TC-SEC-1 · TC-AI-4 |
| US-22 | TC-LB-1 · TC-FO-1 · TC-NGX-1 · TC-BLD-1 · TC-SYS-1 |
| US-23 | TC-G5-1 … TC-G5-6 · TC-OUT-1 |

---

## 7. Exit Criteria (ข้อสรุป "ส่งมอบได้" ต้องผ่านครบทุกข้อ)

| รหัส | เงื่อนไข (ตัวเลข) | วัดจาก |
|---|---|---|
| EX-1 | Test Case ที่ได้รันและมีผล = **100%** (119 / 119) = 118 ข้อจากรอบ A (`BUG_MODE=0`) + TC-BUG-1 จากรอบ B (`BUG_MODE=1`) และ C (`BUG_MODE=0`) · ไม่มีข้อ "ไม่ได้รัน" · ผลรายข้อของรอบ B ไม่นับใน EX-1 – EX-3 | `TEST-REPORT.md` |
| EX-2 | Test Case ระดับ **P1 ผ่าน 100%** (57 / 57 = 56 ข้อในรอบ A + TC-BUG-1 · รวม 17 ข้อของ PROBLEM §9 และทุกข้อในหัวข้อ 5) | `TEST-REPORT.md` |
| EX-3 | Test Case ทั้งหมดผ่าน **≥ 95%** (≥ 114 / 119 · นับรอบ A 118 ข้อ + TC-BUG-1 1 ข้อ) · ข้อที่ไม่ผ่านจัดสาเหตุ (เว็บผิด / แผนผิด / สคริปต์ผิด) **100%** | `TEST-REPORT.md` |
| EX-4 | ข้อบกพร่องระดับ **สูง** ที่ยังเปิดอยู่ = **0** · ระดับกลางที่เปิดอยู่ **≤ 3** และมีวิธีเลี่ยงบันทึกไว้ | `TEST-REPORT.md` |
| EX-5 | GIF ครบ **100%** ของ Test Case (119 ไฟล์ `hw/evidence/gif/TC-*.gif` · TC-BUG-1 ใช้ฉากรอบ B) · ทุกไฟล์กว้าง 960 px · 10 fps · **≤ 3 MB** | `hw/evidence/gif/` |
| EX-6 | health 200 ภายใน **600 วินาที** ใน clone สะอาด (TC-SYS-1) · ชุด 30 ภาพได้สถานะสุดท้ายครบภายใน **60 วินาที** (TC-G1-4) | ผล TC |
| EX-7 | test vector ผ่าน **100%** ทั้ง JS และ Python (TC-ANS-2 · TC-ANS-3) | ผล `node --test` · `pytest` |
| EX-8 | รอบ B (`BUG_MODE=1`): Test Case ล้มครอบคลุม **≥ 3** กติกาที่ต่างกันในกลุ่ม R1–R4 · G3–G6 · รอบ C (`BUG_MODE=0`): ข้อที่ล้มเหล่านั้นผ่าน **100%** (TC-BUG-1) | `BUG-HUNT.md` · `hw/test/evidence/bughunt/` |

ถ้าข้อใดไม่ผ่าน ข้อสรุปใน `DELIVERY.md` ต้องเป็น "ยังส่งมอบไม่ได้" พร้อมรายการที่ขาด

## 8. Suspension และ Resumption

| เรื่อง | เงื่อนไข |
|---|---|
| หยุดรันชั่วคราว | health ไม่ตอบ 200 เกิน 600 วินาที · หรือ Test Case P1 ล้มเกิน 10 ข้อในรอบเดียว (สงสัยปัญหาสภาพแวดล้อม) · หรือ reset ไม่ล้างข้อมูล |
| กลับมารันต่อ | แก้สาเหตุแล้ว รัน EN-1 – EN-4 ผ่าน → รันใหม่ทั้งกลุ่มที่ได้รับผล (ไม่ใช้ผลจากรอบที่สภาพแวดล้อมเสีย) |

## 9. การจัดระดับข้อบกพร่องและสาเหตุ

| ระดับ | นิยาม | ตัวอย่าง |
|---|---|---|
| สูง | กติกา R1–R4 / G1–G12 ผิดที่ค่าขอบ · ข้อมูลข้ามเขตหรือข้ามสิทธิ์ · ระบบเปิดไม่ได้ · ชุดที่ถูกปฏิเสธมีแถวถูกบันทึก · ข้อ V ใดไม่ผ่าน | `c6_b4_t0` ได้ `WARN` · `staff2` เห็นแถว U1 |
| กลาง | `data-*` หรือข้อความผิดรูปแบบแต่ค่าถูก · Should ไม่ทำงาน · ข้อความ error ไม่เป็นภาษาไทย | `build-stamp` ไม่มี commit · หน้าผลไม่โหลดเอง |
| ต่ำ | ความสวยงาม · การจัดวาง | ข้อความล้นกรอบ |

| สาเหตุ (D4b) | ใช้เมื่อ |
|---|---|
| เว็บผิด | ผลจริงขัดกับไฟล์โจทย์/REQUIREMENTS และผลที่คาดในแผนถูก |
| แผนผิด | ผลที่คาดในแผนขัดกับไฟล์โจทย์ (ต้องอ้างบรรทัดของโจทย์) · ห้ามแก้ผลที่คาดโดยไม่มีหลักฐานนี้ |
| สคริปต์ผิด | สคริปต์ Playwright/สคริปต์ทดสอบเลือก element ผิด รอไม่พอ หรือสร้างไฟล์ทดสอบผิดขนาด |

## 10. ความเสี่ยงของการทดสอบ

| ความเสี่ยง | ผลกระทบ | การรับมือ |
|---|---|---|
| ชุดทดสอบของผู้สอนอาจใช้ไฟล์ 5 MB ที่ไม่ใช่ภาพจริงแต่ชื่อ `.jpg` | การตรวจ magic bytes (D5) อาจทำให้ V7 ไม่ผ่าน | มีทั้ง TC-G2-2 (JPEG จริง 5 MB → รับ) และ TC-G2-6 (เนื้อไม่ใช่ภาพ → ปฏิเสธ) · ถ้าพบผลขัดกันให้รายงาน `BOARD:` ให้ผู้ควบคุมตัดสิน |
| เวลาของ mock (200 ms) และ Failover ทำให้ทดสอบไม่นิ่ง | ผลสลับผ่าน/ไม่ผ่าน | รอด้วย poll ตามสถานะ ไม่ใช้ `sleep` ตายตัว · รันซ้ำ 1 ครั้งก่อนจัดเป็นเว็บผิด และบันทึกว่ารันซ้ำ |
| G6 ต้องสร้างรายการค้าง 200 รายการ · G10 ต้อง 67–73 รายการ | ใช้เวลานาน | ส่งผ่าน API ด้วย `request` ของ Playwright ในขั้นเตรียม แล้วตรวจผลผ่าน UI · ใช้ไฟล์ขนาดเล็ก 640 × 640 |
| วันของรายงานคร่อมเที่ยงคืนเวลาไทยระหว่างรัน | ตัวเลขรายงานแยก 2 วัน | ไม่รัน G9/G10 ระหว่าง 23:55–00:05 น. เวลาไทย · ทดสอบขอบวันที่ระดับฟังก์ชัน (TC-G9-7) |

## 11. ตารางเวลาและผู้รับผิดชอบ

| ขั้น | ผู้ทำ | ไฟล์ |
|---|---|---|
| เขียนแผน + Charter | Claude `yolo1` (B13 รอบ 1) · Claude `yolo2` (B13 รอบแก้ไข 2) | `TEST-PLAN.md` · `CHARTERS.md` |
| ตรวจไขว้ต่างค่าย | Codex `cyolo1` | หัวข้อ 12 ของแผนนี้ → `PLAN-REVIEW.md` (B14 คัดลอกและอ้าง `ledger.jsonl`) |
| สำรวจตาม Charter (เขียนผลที่คาดก่อนผลที่พบ) | B14 | `EXPLORATION.md` |
| รัน e2e รอบ A + GIF + จัดสาเหตุ | B14 | `hw/test/e2e/` · `hw/test/TEST-REPORT.md` · `hw/evidence/gif/` |
| BUG-HUNT รอบ B (`BUG_MODE=1`) + รอบ C | B14 | `hw/test/BUG-HUNT.md` · `hw/test/evidence/bughunt/` |

## 12. บันทึกการตรวจไขว้ (D3)

| รอบ | ผู้เขียน | ผู้ตรวจ | ผล |
|---|---|---|---|
| 1 | Claude Code `yolo1` (Anthropic) | Codex CLI `cyolo1` (OpenAI) | `CHANGES` · ข้อรุนแรงสูง 2 ข้อ · ข้ออื่น 1 ข้อ · ยืนยันว่ามี 119 TC ไม่ซ้ำ · ครบ 17 ข้อขั้นต่ำ · traceability ครบทุก FR และ BR · มี 6 charter |
| 2 | Claude Code `yolo2` (Anthropic) | Codex CLI `cyolo1` (OpenAI) · รอตรวจซ้ำ | แก้ครบทุกข้อตามตารางด้านล่าง |

| # | ระดับ | ข้อบกพร่องที่ผู้ตรวจพบ (รอบ 1) | ผลการแก้ (รอบ 2) | สถานะ |
|---|---|---|---|---|
| 1 | **สูง** | EX-1 ให้รัน 119 TC ใน `BUG_MODE=0` แต่ TC-BUG-1 ต้องรันใน `BUG_MODE=1` และคาดให้เทสต์ล้ม ≥ 3 กติกา · รอบและวิธีนับผลจึงขัดกัน | เพิ่มหัวข้อ 2.1 แยกเป็น 3 รอบ: A (`BUG_MODE=0` · 118 TC) · B (`BUG_MODE=1` · BUG-HUNT) · C (`BUG_MODE=0` · รันซ้ำข้อที่ล้ม) · กำหนดว่าผลรายข้อของรอบ B ไม่นับใน EX-1 – EX-3 · ผลของรอบ B และ C รวมเป็นผลของ TC-BUG-1 1 ข้อ · แก้แถว TC-BUG-1 · EX-1 · EX-2 · EX-3 · EX-5 · EX-8 และค่า env ในหัวข้อ 2 | แก้แล้ว |
| 2 | **สูง** | แผนสั่ง reset ก่อนทุก TC แต่หลายเคสต้องใช้ผลจากเคสก่อนหน้า (เช่น TC-G8-9 · TC-G9-2 · TC-G11-2) จึงรันตามที่เขียนไม่ได้ | เปลี่ยนเป็น reset ครั้งเดียวต่อหน่วยการรัน (RU) · เพิ่มหัวข้อ 2.2 ระบุ RU ทุกชุดที่ขึ้นต่อกัน (RU-G4 · RU-G5 · RU-G6 · RU-G8-9 · RU-REP-U2 · RU-G12 · RU-OUT · RU-FO) พร้อมลำดับ TC · เงื่อนไขก่อนเริ่ม · ขั้นเตรียมเมื่อรันเดี่ยว · ลำดับ RU ในรอบ A · ห้ามใช้ `describe.serial` · TC-G8-9 มีขั้นเตรียมของตัวเอง ไม่ใช้ผลของ TC-G8-2 · ย้าย TC-G11-1 ให้รันก่อน TC-G9-2 เพราะ TC-G9-2 แก้ข้อมูล · TC-G12-4 ระบุขั้นสร้างรายการ `OK` · ระบุ RU ในแถว TC ที่ขึ้นต่อกันทุกแถว | แก้แล้ว |
| 3 | กลาง | (ก) ให้แก้ path GIF จาก `hw/evidence/gif/` เป็น `hw/test/evidence/gif/` · (ข) บันทึกผลตรวจไขว้และผลแก้ข้อรุนแรงสูงใน `PLAN-REVIEW.md` | (ก) **ไม่เปลี่ยน path** · โครง repo ใน `FORMATS-AND-REPO.md` (หัวข้อ "โครงของ repository ที่ส่ง") กำหนด `hw/evidence/gif/` เป็นที่เก็บ `gpu-*.gif` และ `TC-*.gif` · ส่วน `hw/test/evidence/` เป็นที่เก็บหลักฐานอื่นของการทดสอบ (เช่น `bughunt/`) · CONTRACT §7 ก็ระบุ `hw/evidence/gif/TC-*.gif` · แก้ให้ชัดขึ้นโดยใช้ path เต็มจากราก repo ในหัวข้อ 2 · EX-5 และหัวข้อ 11 · (ข) `PLAN-REVIEW.md` เป็นไฟล์ของ B14 ตาม CONTRACT §7 และบล็อก B13 เขียนได้เฉพาะ `TEST-PLAN.md` จึงบันทึกไว้ในหัวข้อ 12 นี้ · B14 คัดลอกลง `PLAN-REVIEW.md` พร้อมอ้าง `ledger.jsonl` | แก้แล้ว (ก ชี้แจงพร้อมหลักฐาน) |
