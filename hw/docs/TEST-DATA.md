# TEST-DATA · RoadCount (ข้อ 1 · แทร็ก A · เลขผู้สอบ 12)

ข้อมูลทดสอบของ **ทุกค่าขอบ** ของ R1–R4 และกติกากลาง G1–G12 สำหรับ Test Plan (`hw/test/TEST-PLAN.md`) และชุดทดสอบ e2e (`hw/test/e2e/`) · ค่าที่คาดหวังคำนวณจากไฟล์โจทย์ (`PROBLEM.md` หัวข้อ 4–5 · ตารางกติกากลาง) และ [`REQUIREMENTS.md`](REQUIREMENTS.md) หัวข้อ 2 · **ห้ามแก้ค่าที่คาดหวังเพื่อให้ผ่าน**

## 0. หลักการสร้างไฟล์ทดสอบ

| เรื่อง | ข้อกำหนด |
|---|---|
| ผลของโมเดลในโหมดจำลอง | มาจากชื่อไฟล์ `c<car>_b<bus>_t<truck>` · มีข้อความต่อท้ายได้ (`c16_b0_t0_a.jpg`) · ชื่อแบบอื่น = `c5_b0_t0` |
| ขนาดภาพ | ภาพ JPEG จริงที่มี header ถูกต้อง (web อ่านขนาดจาก header เพื่อใช้กับ R4) · R1–R3 ใช้ **640 × 640** ตามตารางค่าขอบของโจทย์ |
| ชื่อซ้ำ | ถ้าต้องส่งภาพจำนวนเดียวกันหลายภาพ ให้ต่อท้าย `_01`, `_02`, … เพื่อให้ `data-item` ไม่ซ้ำ (ไม่เปลี่ยนผลของ mock) |
| ก่อนแต่ละกรณี | `POST /api/test/reset` พร้อม header `X-Test-Key: hw-test-key` |
| ตัวสร้างไฟล์ | สคริปต์ Python + Pillow ในหัวข้อ 7 (สร้างตอนรันทดสอบ ไม่ต้อง commit ไฟล์ภาพ 5 MB) |

นิยาม: T = `car` + `bus` + `truck` · H = `bus` + `truck` · H% = H × 100 ÷ T (แสดงเพื่ออ่านง่าย · ระบบเทียบด้วย H × 100 > 40 × T)

---

## 1. R1–R4 · ค่าขอบทุกจุด (ส่งด้วย `staff1` ชุดปกติ)

| Test Case | ไฟล์ | ขนาดภาพ | car · bus · truck | T | H (H%) | R1 | R2 | R3 | R4 | **ผลที่คาด (G7)** |
|---|---|---|---|---|---|---|---|---|---|---|
| TC-R1-1 | `c15_b0_t0.jpg` | 640 × 640 | 15 · 0 · 0 | 15 | 0 (0%) | `OK` | — | — | — | **`OK`** |
| TC-R1-2 | `c16_b0_t0.jpg` | 640 × 640 | 16 · 0 · 0 | 16 | 0 (0%) | `WARN` | — | — | — | **`WARN`** |
| TC-R1-3 | `c17_b0_t0.jpg` | 640 × 640 | 17 · 0 · 0 | 17 | 0 (0%) | `WARN` | — | — | — | **`WARN`** |
| TC-R1-4 | `c30_b0_t0.jpg` | 640 × 640 | 30 · 0 · 0 | 30 | 0 (0%) | `WARN` | — | — | — | **`WARN`** |
| TC-R1-5 | `c31_b0_t0.jpg` | 640 × 640 | 31 · 0 · 0 | 31 | 0 (0%) | `ALERT` | — | — | — | **`ALERT`** |
| TC-R1-6 | `c32_b0_t0.jpg` | 640 × 640 | 32 · 0 · 0 | 32 | 0 (0%) | `ALERT` | — | — | — | **`ALERT`** |
| TC-R2-1 | `c7_b3_t0.jpg` | 640 × 640 | 7 · 3 · 0 | 10 | 3 (30%) | `OK` | — (300 ≤ 400) | — | — | **`OK`** |
| TC-R2-2 | `c6_b4_t0.jpg` | 640 × 640 | 6 · 4 · 0 | 10 | 4 (40%) | `OK` | — (400 = 400 ไม่เกิน) | — | — | **`OK`** |
| TC-R2-3 | `c5_b5_t0.jpg` | 640 × 640 | 5 · 5 · 0 | 10 | 5 (50%) | `OK` | `WARN` (500 > 400) | — | — | **`WARN`** |
| TC-R3-1 | `c9_b0_t7.jpg` | 640 × 640 | 9 · 0 · 7 | 16 | 7 (43.8%) | `WARN` | `WARN` | — (7 < 8) | — | **`WARN`** |
| TC-R3-2 | `c8_b0_t8.jpg` | 640 × 640 | 8 · 0 · 8 | 16 | 8 (50%) | `WARN` | `WARN` | `ALERT` | — | **`ALERT`** |
| TC-R3-3 | `c7_b0_t9.jpg` | 640 × 640 | 7 · 0 · 9 | 16 | 9 (56.3%) | `WARN` | `WARN` | `ALERT` | — | **`ALERT`** |
| TC-R4-1 | `c5_b0_t0.jpg` | **640 × 319** | 5 · 0 · 0 | 5 | 0 | `OK` | — | — | `INVALID` (319 < 320) | **`INVALID`** |
| TC-R4-2 | `c5_b0_t0.jpg` | **640 × 320** | 5 · 0 · 0 | 5 | 0 | `OK` | — | — | — (320 ไม่ < 320) | **`OK`** |
| TC-R4-3 | `c5_b0_t0.jpg` | **640 × 321** | 5 · 0 · 0 | 5 | 0 | `OK` | — | — | — | **`OK`** |
| TC-PRI-1 | `c2_b0_t8.jpg` | **640 × 319** | 2 · 0 · 8 | 10 | 8 (80%) | `OK` | `WARN` | `ALERT` | `INVALID` | **`INVALID`** (G7) |
| TC-MOCK-1 | `photo.jpg` | 640 × 640 | 5 · 0 · 0 (ค่าตั้งต้น) | 5 | 0 | `OK` | — | — | — | **`OK`** |

ทุกแถวที่คาด: `data-status` = `data-original-status` = ผลที่คาด · `data-attempts="1"` · `data-urgent="false"` · `data-unit="U1"` · `data-seq` ไม่ว่าง · `data-upstream` ขึ้นต้น `127.0.0.1:8` · `data-request-id` 32 ตัวฐาน 16

### 1.1 ข้อมูลเสริมของ R1–R4 และ G7 (ไม่บังคับ แต่ช่วยจับบั๊ก)

| รหัสแนะนำ | ไฟล์ | ขนาดภาพ | ผลที่คาด | เหตุผล |
|---|---|---|---|---|
| TC-R2-4 | `c0_b0_t0.jpg` | 640 × 640 | `OK` | T = 0 → R2 ไม่ใช้ (ต้อง T ≥ 1) |
| TC-R2-5 | `c0_b1_t0.jpg` | 640 × 640 | `WARN` | T = 1 · H 100% · R2 เลื่อนเป็น `WARN` แม้ T < 16 |
| TC-R3-4 | `c0_b0_t8.jpg` | 640 × 640 | `ALERT` | R3 ชนะ R2 (`WARN`) ตาม G7 |
| TC-R4-4 | `c5_b0_t0.jpg` | **319 × 640** | `INVALID` | ด้านสั้นเป็นความกว้าง |
| TC-R4-5 | `c5_b0_t0.png` | **640 × 319** (PNG) | `INVALID` | อ่านขนาดจาก IHDR ของ PNG |
| TC-PRI-2 | `c31_b0_t0.jpg` | **640 × 319** | `INVALID` | R1 `ALERT` แพ้ R4 |
| TC-MOCK-2 | `c12_b1_t3_a.jpg` | 640 × 640 | `WARN` | ข้อความต่อท้าย `_a` · T 16 · H 25% |
| TC-MOCK-3 | `C16_B0_T0.JPG` | 640 × 640 | `WARN` | ไม่สนตัวพิมพ์ |

---

## 2. G1 · G2 · G3 · ขนาดชุด ชนิดไฟล์ และงานด่วน

ชุดที่ถูกปฏิเสธต้อง: แสดงข้อความใน `submit-error` · **ไม่มีแถวใหม่** ใน `/results` (นับ `result-row` ก่อนและหลังเท่ากัน)

| Test Case แนะนำ | กติกา | ข้อมูลที่ส่ง (`staff1`) | ด่วน | ผลที่คาด |
|---|---|---|---|---|
| TC-G1-1 | G1 | ไม่เลือกไฟล์ (0 ไฟล์) | ไม่ | ปฏิเสธ 400 `G1_EMPTY` · 0 แถว |
| TC-G1-2 | G1 | 1 ไฟล์ `c1_b0_t0_01.jpg` | ไม่ | รับ 1 แถว |
| TC-G1-3 | G1 | 29 ไฟล์ `c1_b0_t0_01.jpg` … `_29.jpg` | ไม่ | รับ 29 แถว |
| TC-G1-4 | G1 | 30 ไฟล์ `c1_b0_t0_01.jpg` … `_30.jpg` | ไม่ | รับ 30 แถว · สถานะสุดท้ายครบใน 60 วินาที |
| TC-G1-5 | G1 | 31 ไฟล์ `c1_b0_t0_01.jpg` … `_31.jpg` | ไม่ | ปฏิเสธทั้งชุด 400 `G1_TOO_MANY` · 0 แถว |
| TC-G2-1 | G2 | `c3_b0_t0_size.jpg` ขนาด **5,242,879** ไบต์ | ไม่ | รับ |
| TC-G2-2 | G2 | `c3_b0_t0_size.jpg` ขนาด **5,242,880** ไบต์ (5 × 1024 × 1024) | ไม่ | รับ |
| TC-G2-3 | G2 | `c3_b0_t0_size.jpg` ขนาด **5,242,881** ไบต์ + `c1_b0_t0.jpg` ปกติ 1 ไฟล์ | ไม่ | ปฏิเสธทั้งชุด 400 `G2_SIZE` · 0 แถว |
| TC-G2-4 | G2 | `c1_b0_t0.jpg` + `anim.gif` (GIF จริง) | ไม่ | ปฏิเสธทั้งชุด 400 `G2_TYPE` · 0 แถว |
| TC-G2-5 | G2 | `c1_b0_t0.jpg` + `notes.txt` (ข้อความ) | ไม่ | ปฏิเสธทั้งชุด `G2_TYPE` |
| TC-G2-6 | G2 | `fake.jpg` (ไบต์ข้อความ ไม่ใช่ JPEG แต่ใช้นามสกุล `.jpg`) | ไม่ | ปฏิเสธ `G2_TYPE` (ตรวจ magic bytes · CONTRACT D5) |
| TC-G2-7 | G2 | `c1_b0_t0.png` (PNG จริง 640 × 640) | ไม่ | รับ |
| TC-G3-1 | G3 | 4 ไฟล์ `c1_b0_t0_u01.jpg` … `_u04.jpg` | **ใช่** | รับ 4 แถว `data-urgent="true"` |
| TC-G3-2 | G3 | 5 ไฟล์ `c1_b0_t0_u01.jpg` … `_u05.jpg` | **ใช่** | รับ 5 แถว `data-urgent="true"` |
| TC-G3-3 | G3 | 6 ไฟล์ `c1_b0_t0_u01.jpg` … `_u06.jpg` | **ใช่** | ปฏิเสธทั้งชุด 400 `G3_URGENT_LIMIT` · 0 แถว |
| TC-G3-4 | G3 | 6 ไฟล์ ชุดเดียวกับ TC-G3-3 | ไม่ | รับ 6 แถว `data-urgent="false"` |

หมายเหตุ TC-G2-6: ข้อกำหนดของเว็บไม่ได้บอกว่าชุดทดสอบของผู้สอนใช้ไฟล์ 5 MB แบบใด จึงต้องทดสอบทั้งไฟล์ JPEG จริงที่เติมไบต์จนได้ขนาดพอดี (TC-G2-2 ต้องรับ) และไฟล์ที่ไม่ใช่ภาพ (TC-G2-6 ต้องปฏิเสธ) · ถ้าพบว่าการตรวจ magic bytes ทำให้ V7 ไม่ผ่าน ให้รายงาน `BOARD:` ไม่แก้ค่าที่คาดหวังเอง

---

## 3. G4 · ลำดับ 4 : 1 (ตรวจจาก `data-seq`)

| ขั้น | การกระทำ |
|---|---|
| 1 | reset → `POST /api/test/dispatcher {"paused": true}` |
| 2 | `staff1` ส่งชุดปกติ 10 ไฟล์ `c1_b0_t0_n01.jpg` … `_n10.jpg` (N1–N10) |
| 3 | `staff1` ส่งชุดด่วน 5 ไฟล์ `c1_b0_t0_u01.jpg` … `_u05.jpg` (U1–U5) |
| 4 | `staff2` ส่งชุดด่วน 5 ไฟล์ `c1_b0_t0_u06.jpg` … `_u10.jpg` (U6–U10) |
| 5 | `POST /api/test/dispatcher {"paused": false}` → รอจนครบ 20 แถวมีสถานะสุดท้าย (ดูด้วย `reviewer1`) |

**ลำดับที่คาด (`data-seq` 1 → 20):** U1 U2 U3 U4 **N1** U5 U6 U7 U8 **N2** U9 U10 N3 N4 N5 N6 N7 N8 N9 N10

| จุดค่าขอบ | ข้อมูลที่ตรวจ | ผลที่คาด |
|---|---|---|
| ด่วนติดกัน 3 → ถัดไปเป็นด่วนได้ | `data-seq` 4 | U4 (ด่วน) |
| ด่วนติดกัน 4 → ถัดไปต้องเป็นปกติ | `data-seq` 5 และ 10 | N1 · N2 (ปกติ) |
| ไม่มีปกติรอ → ด่วนติดกันกี่รายการก็ได้ | reset · หยุด · ส่งเฉพาะชุดด่วน 5 + 5 · เปิด | `data-seq` 1–10 เป็นด่วนทั้งหมด (ด่วนติดกัน 10) |
| ด่วนทุกรายการก่อนปกติรายการที่ 3 | `data-seq` ของ U10 < ของ N3 | 12 < 13 |
| เรียงตามเวลารับในกลุ่มเดียวกัน | N1 < N2 < … · U1 < U2 < … | เป็นจริงทุกคู่ |

---

## 4. G5 · ลองซ้ำ 3 ครั้ง

ส่งชุดปกติ 1 ชุด (`staff1`) 4 ไฟล์ ขนาด 640 × 640:

| Test Case แนะนำ | ไฟล์ | พฤติกรรมของ mock | ผลที่คาด | `data-attempts` |
|---|---|---|---|---|
| TC-G5-1 | `c5_b0_t0_fail2.jpg` | 500 · 500 · 200 | `OK` (ผลตามชื่อไฟล์) | `3` |
| TC-G5-2 | `c16_b0_t0_fail2.jpg` | 500 · 500 · 200 | `WARN` | `3` |
| TC-G5-3 | `c5_b0_t0_poison.jpg` | 500 · 500 · 500 | `ERROR` · ไม่มีครั้งที่ 4 | `3` |
| TC-G5-4 | `c3_b0_t0.jpg` | 200 | `OK` (รายการอื่นในชุดได้ผลครบ) | `1` |

- ค่าขอบ 3 จุด: ล้ม 2 ครั้งแล้วครั้งที่ 3 สำเร็จ → ได้ผลตามปกติ · ล้ม 3 ครั้ง → `ERROR` · `data-attempts` ไม่เกิน 3 (รอเพิ่ม 10 วินาทีแล้วยังเป็น `3`)
- ส่ง `c5_b0_t0_poison.jpg` ใหม่เป็นชุดใหม่ได้ (ได้แถวใหม่อีกแถว) — แสดงว่า "ผู้ส่งงานส่งรายการนั้นใหม่ได้"
- `data-seq` ของรายการที่ลองซ้ำได้ครั้งเดียว ไม่เปลี่ยนระหว่างลองซ้ำ

---

## 5. G6 · เพดาน 429

เตรียม: reset → หยุด Dispatcher (รายการค้างเป็น `QUEUED` จึงนับเข้า P) · ใช้ `staff1` และ `staff2` สลับกันได้ (P นับทั้งระบบ) · ไฟล์ชื่อ `c1_b0_t0_<เลข>.jpg`

| Test Case แนะนำ | P ก่อนส่ง | ชุดที่ส่ง | P + n | ผลที่คาด |
|---|---|---|---|---|
| TC-G6-1 | 180 (ปกติ 6 ชุด × 30) | ปกติ 19 | **199** | รับ 201 · `telemetry-pending` = 199 |
| TC-G6-2 | 199 | ปกติ 1 | **200** | รับ 201 · `telemetry-pending` = 200 |
| TC-G6-3 | 200 | ปกติ 1 | **201** | **429** · header `Retry-After: 60` · `submit-error` แสดง 60 วินาที · ไม่มีแถวใหม่ |
| TC-G6-4 | 200 | ปกติ 9 | 209 | 429 · `Retry-After: 120` (⌈9 ÷ 8⌉ × 60) |
| TC-G6-5 | 200 | **ด่วน** 5 | ไม่นับ | รับ 201 · `telemetry-pending` ยังเป็น 200 |
| TC-G6-6 | 200 | ปกติ 1 หลังเปิด Dispatcher และรอจน P ลดเหลือ 0 | 1 | รับ |

ตารางสูตร `Retry-After` = max(60, ⌈(P + n − 200) ÷ 8⌉ × 60): P + n = 201 → 60 · 208 → 60 · 209 → 120 · 216 → 120 · 217 → 180

---

## 6. G7 – G12

### 6.1 G7 · ลำดับสถานะ

ใช้ TC-PRI-1 · TC-PRI-2 · TC-R3-2 · TC-R3-4 (หัวข้อ 1) · ลำดับ `INVALID` > `ALERT` > `WARN` > `OK`

### 6.2 G8 · การแก้ผล (`reviewer1` แก้รายการ `c5_b0_t0.jpg` ที่ได้ `OK` เป็น `WARN`)

จำนวนตัวอักษร = Unicode code point หลังตัดช่องว่างหัวท้าย

| Test Case แนะนำ | เหตุผลที่พิมพ์ | ความยาวหลัง trim | ผลที่คาด |
|---|---|---|---|
| TC-G8-1 | `abcdefghi` | 9 | ปฏิเสธ · `override-error` · สถานะไม่เปลี่ยน |
| TC-G8-2 | `abcdefghij` | 10 | รับ · `data-status="WARN"` · `data-original-status="OK"` |
| TC-G8-3 | `abcdefghijk` | 11 | รับ |
| TC-G8-4 | `␠␠abcdefghi␠␠` (␠ = ช่องว่าง) | 9 | ปฏิเสธ (ช่องว่างหัวท้ายไม่นับ) |
| TC-G8-5 | `ภาพนับผิด` | 9 (สระและวรรณยุกต์นับตัวละ 1) | ปฏิเสธ |
| TC-G8-6 | `นับผิดครับ` | 10 | รับ |
| TC-G8-7 | `ภาพนับรถผิด` | 11 | รับ |
| TC-G8-8 | ล็อกอิน `staff1` / `admin1` | — | ไม่มีปุ่ม `override-open` · `POST /api/items/:id/override` → 403 |
| TC-G8-9 | แก้ซ้ำครั้งที่ 2 (`WARN` → `ALERT` เหตุผล 10 ตัว) | 10 | `data-status="ALERT"` · `data-original-status` ยังเป็น `OK` · ตาราง `overrides` มี 2 แถว (สถานะเดิม ผู้แก้ เวลา) |

### 6.3 G9 · G10 · อัตราปกติและสีแดง (หน้า `/report` วันนี้ · `reviewer1`)

ใช้ภาพ 640 × 640: `c5_b0_t0_<เลข>.jpg` → `OK` · `c16_b0_t0_<เลข>.jpg` → `WARN` · `c31_b0_t0_<เลข>.jpg` → `ALERT` · `c5_b0_t0_<เลข>.jpg` ขนาด 640 × 319 → `INVALID` · `c5_b0_t0_poison_<เลข>.jpg` → `ERROR` · ชุดละไม่เกิน 30 ภาพ

| Test Case แนะนำ | เขต (ผู้ส่ง) | ข้อมูล | OK ÷ (OK+WARN+ALERT) | `data-ok-rate` | `data-alert` | `data-total` |
|---|---|---|---|---|---|---|
| TC-G10-1 | `U1` (`staff1`) | OK 51 · WARN 22 (3 ชุด: 30 + 30 + 13) | 51 ÷ 73 = 69.863… | **`69.9`** | **`red`** | 73 |
| TC-G10-2 | `U2` (`staff2`) | OK 7 · WARN 3 · INVALID 2 · ERROR 1 | 7 ÷ 10 = 70.0 | **`70.0`** | **`none`** | 13 |
| TC-G10-3 | `U1` (หลัง reset) | OK 47 · WARN 20 (3 ชุด: 30 + 30 + 7) | 47 ÷ 67 = 70.149… | **`70.1`** | **`none`** | 67 |
| TC-G9-1 | `U2` ของ TC-G10-2 | (ตรวจว่าไม่นับ `INVALID` `ERROR` ในตัวหาร) | 7 ÷ 10 | `70.0` | `none` | 13 · `data-n-invalid` 2 · `data-n-error` 1 |
| TC-G9-2 | `U2` ของ TC-G10-2 แล้วแก้ผล 1 รายการ `OK` → `WARN` | OK 6 · WARN 4 | 6 ÷ 10 = 60.0 | `60.0` | `red` | 13 (ใช้สถานะหลังแก้) |
| TC-G9-3 | `U1` หลัง reset ไม่ส่งอะไร | ไม่มีรายการ | ตัวหาร 0 | `NA` | `none` | 0 |
| TC-G9-4 | `U1` | INVALID 2 เท่านั้น | ตัวหาร 0 | `NA` | `none` | 2 |
| TC-G9-5 | `U1` | OK 1 · WARN 15 | 1 ÷ 16 = 6.25 | `6.3` (ปัดครึ่งขึ้น) | `red` | 16 |
| TC-G9-6 | `U1` | OK 2 · ALERT 1 | 2 ÷ 3 = 66.666… | `66.7` | `red` | 3 |

ทางลัดที่ลดจำนวนภาพ: ส่ง OK ทั้งหมดแล้วให้ `reviewer1` แก้ผลบางรายการเป็น `WARN` ได้ (G9 ใช้สถานะหลังแก้) · ค่าขอบของ G10 ทั้ง 3 จุดต้องใช้ตัวหารอย่างน้อย 73 / 10 / 67 รายการตามตาราง (ตัวหารที่เล็กกว่านี้ให้ `69.9` หรือ `70.1` ไม่ได้) · วันของรายการตาม Asia/Bangkok ทดสอบที่ระดับฟังก์ชัน: `2026-12-20T16:59:59.999Z` → `2026-12-20` · `2026-12-20T17:00:00.000Z` → `2026-12-21`

### 6.4 G11 · CSV (ข้อมูลของ TC-G10-2 · วันที่ D)

```csv
date,unit,total,ok,warn,alert,invalid,error,ok_rate
D,U1,0,0,0,0,0,0,NA
D,U2,13,7,3,0,2,1,70.0
```

ตรวจ: บรรทัดแรกตรงตัวอักษร · 1 บรรทัดต่อเขต (`U1` แล้ว `U2`) · ทุกตัวเลขตรงกับ `data-total` `data-n-ok` `data-n-warn` `data-n-alert` `data-n-invalid` `data-n-error` `data-ok-rate` ของ `report-row` เดียวกัน

### 6.5 G12 · สิทธิ์

| Test Case แนะนำ | บัญชี | การกระทำ | ผลที่คาด |
|---|---|---|---|
| TC-G12-1 | `staff1` ส่ง `c1_b0_t0_s1.jpg` · `staff2` ส่ง `c1_b0_t0_s2.jpg` | `staff2` เปิด `/results` | เห็นเฉพาะแถว `data-unit="U2"` (ไม่มี `c1_b0_t0_s1.jpg`) |
| TC-G12-2 | `reviewer1` | เปิด `/results` | เห็นทั้ง 2 แถว (`U1` และ `U2`) |
| TC-G12-3 | `admin1` | เปิด `/submit` · `POST /api/batches` | 403 · ไม่มีแถวใหม่ |
| TC-G12-4 | `admin1` | `POST /api/items/:id/override` | 403 |
| TC-G12-5 | `staff1` | เปิด `/telemetry` | 403 |
| TC-G12-6 | `staff1` | เปิด `/report` | 403 |
| TC-G12-7 | ไม่ได้ล็อกอิน | เปิด `/results` | ถูกพาไป `/login` |
| TC-AUTH-1 | `staff1` รหัส `wrong-pass` | ล็อกอิน | `login-error` แสดง · อยู่หน้า `/login` |
| TC-AUTH-2 | ทั้ง 4 บัญชี รหัส `Hw-test-pass` | ล็อกอิน | สำเร็จทุกบัญชี |

### 6.6 NGINX · Failover · หน้าสถานะ (V15 · V16)

| Test Case แนะนำ | ข้อมูล | ผลที่คาด |
|---|---|---|
| TC-LB-1 | ส่ง 30 ไฟล์ `c1_b0_t0_01.jpg` … `_30.jpg` | `upstream-row` 2 แถว (`127.0.0.1:8101` · `127.0.0.1:8201`) `data-count` > 0 ทั้งคู่ · `hw/app/logs/nginx_access.log` มีทั้ง 2 ที่อยู่ |
| TC-FO-1 | `docker compose stop mock-ai-1` → รอ 10 วินาที → ส่ง 20 ไฟล์ `c1_b0_t0_f01.jpg` … `_f20.jpg` | สถานะสุดท้ายไม่ใช่ `ERROR` ครบ 20 · แถว `127.0.0.1:8201` เป็น `down` |
| TC-TEL-1 | หยุด Dispatcher → ส่งปกติ 12 + ด่วน 3 | `telemetry-pending` = 12 |

---

## 7. ตัวสร้างไฟล์ทดสอบ (Python 3 + Pillow)

```python
"""Generate RoadCount test images. Usage: python3 make_fixtures.py <out_dir>"""
import os, sys
from PIL import Image

FILE_MAX = 5 * 1024 * 1024  # 5,242,880 bytes (G2)

def make_jpeg(path, w=640, h=640, pad_to=None):
    """Real JPEG with a valid SOF header; pad_to appends bytes after EOI to reach an exact size."""
    tmp = path + ".tmp"
    Image.new("RGB", (w, h), (90, 110, 130)).save(tmp, "JPEG", quality=80)
    if pad_to is not None:
        size = os.path.getsize(tmp)
        assert size <= pad_to, (size, pad_to)
        with open(tmp, "ab") as f:
            f.write(b"\0" * (pad_to - size))
    os.replace(tmp, path)

def make_png(path, w=640, h=640):
    tmp = path + ".tmp"
    Image.new("RGB", (w, h), (90, 110, 130)).save(tmp, "PNG")
    os.replace(tmp, path)

if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for name in ["c15_b0_t0", "c16_b0_t0", "c17_b0_t0", "c30_b0_t0", "c31_b0_t0", "c32_b0_t0",
                 "c7_b3_t0", "c6_b4_t0", "c5_b5_t0", "c9_b0_t7", "c8_b0_t8", "c7_b0_t9", "photo"]:
        make_jpeg(f"{out}/{name}.jpg")                                   # R1-R3 · TC-MOCK-1
    for h in (319, 320, 321):
        os.makedirs(f"{out}/r4_{h}", exist_ok=True)
        make_jpeg(f"{out}/r4_{h}/c5_b0_t0.jpg", 640, h)                  # R4 (same name, different size)
    make_jpeg(f"{out}/r4_319/c2_b0_t8.jpg", 640, 319)                    # TC-PRI-1
    for n, delta in (("lt", -1), ("eq", 0), ("gt", 1)):
        os.makedirs(f"{out}/g2_{n}", exist_ok=True)
        make_jpeg(f"{out}/g2_{n}/c3_b0_t0_size.jpg", pad_to=FILE_MAX + delta)  # G2 5,242,879 / 880 / 881
    Image.new("RGB", (64, 64)).save(f"{out}/anim.gif", "GIF")             # G2 wrong type
    with open(f"{out}/fake.jpg", "wb") as f:
        f.write(b"this is not an image\n")                               # G2 wrong magic bytes
    make_png(f"{out}/c1_b0_t0.png")
```

ตรวจไฟล์ที่สร้าง: `c3_b0_t0_size.jpg` ใน `g2_lt` · `g2_eq` · `g2_gt` มีขนาด 5,242,879 · 5,242,880 · 5,242,881 ไบต์พอดี (`stat -c %s`) · ภาพของ R4 เปิดด้วย Pillow ได้ขนาด 640 × 319 · 640 × 320 · 640 × 321
