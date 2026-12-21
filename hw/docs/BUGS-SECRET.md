# BUGS-SECRET · RoadCount (ข้อ 1 · แทร็ก A · เลขผู้สอบ 12)

> **ผู้ทดสอบ (B14) ห้ามเปิดไฟล์นี้และ `hw/app/web/lib/bug-rules.mjs` ก่อนรัน BUG-HUNT** (`hw/test/BUG-HUNT.md`) · ผู้ใช้ไฟล์นี้: B07 (เขียน `bug-rules.mjs`) และผู้ตรวจงาน

`BUG_MODE=1` ทำให้กติกา **3 ข้อ** ผิดเฉพาะที่ค่าขอบ (เลือกจากกลุ่ม R1–R4 และ G3–G6 ตามโจทย์กลาง ระยะ A4) · `BUG_MODE=0` (ค่าใน `.env.example`) ใช้กติกาที่ถูกทั้งหมด

| # | กติกา | ค่าขอบที่ถูก | ค่าขอบที่ผิดเมื่อ `BUG_MODE=1` | input ที่ค่าขอบ | ผลที่ถูก | ผลเมื่อ `BUG_MODE=1` | ข้อของผู้สอนที่ควรไม่ผ่าน | Test Case ที่ควรจับได้ |
|---|---|---|---|---|---|---|---|---|
| BUG-1 | **R1** ความหนาแน่น | T = 16 → `WARN` (16 ≤ T ≤ 30) | เส้นเลื่อนเป็น T = 17 (`T ≤ 16` → `OK`) | `c16_b0_t0.jpg` 640 × 640 | `WARN` | **`OK`** | V2 | TC-R1-2 |
| BUG-2 | **R2** สัดส่วนรถใหญ่ | H ÷ T = 40% พอดี → ไม่เลื่อนระดับ (`>` เคร่ง) | ใช้ `≥` แทน `>` (H × 100 ≥ 40 × T) | `c6_b4_t0.jpg` 640 × 640 | `OK` | **`WARN`** | V3 | TC-R2-2 |
| BUG-3 | **G6** เพดาน 429 | P + n = 200 → รับ (`≤ 200`) | ใช้ `<` แทน `≤` (P + n < 200 จึงรับ) | หยุด Dispatcher · ค้างปกติ 199 · ส่งชุดปกติ 1 รายการ (P + n = 200) | 201 รับ | **429** `Retry-After: 60` · ไม่บันทึก | V11 | TC-G6-2 |

ทุกบั๊กผิด **เพียง 1 จุด** จาก 3 จุดของค่าขอบ · จุดอื่นยังถูก (ต่ำกว่าเส้น/สูงกว่าเส้น) ผู้ทดสอบที่ทดสอบไม่ครบ 3 จุดจึงจับไม่ได้

---

## BUG-1 · R1 ที่เส้น T = 16

| ข้อ | ค่า |
|---|---|
| กติกาที่ถูก | T ≤ 15 → `OK` · 16 ≤ T ≤ 30 → `WARN` · T ≥ 31 → `ALERT` |
| พฤติกรรมที่ผิด | T ≤ **16** → `OK` · 17 ≤ T ≤ 30 → `WARN` · T ≥ 31 → `ALERT` (off-by-one ที่เส้นล่าง · เส้น T = 31 ยังถูก) |
| ค่าขอบ 3 จุด | `c15_b0_t0` → `OK` (ถูกทั้ง 2 โหมด) · **`c16_b0_t0` → ถูก `WARN` / บั๊ก `OK`** · `c17_b0_t0` → `WARN` (ถูกทั้ง 2 โหมด) |
| ผลข้างเคียงที่คาด | ภาพอื่นที่ T = 16 และ R2 R3 ไม่เข้า ได้ `OK` แทน `WARN` เช่น `c12_b1_t3_a.jpg` (H 25%) · ภาพ T = 16 ที่ R2 หรือ R3 เข้า (`c9_b0_t7` · `c8_b0_t8` · `c7_b0_t9`) ยังได้ผลถูกเพราะ G7 |
| Test Case ที่ควรจับได้ | TC-R1-2 (และ TC-MOCK-2 ถ้ามี) |
| ตรวจในหน่วย | `makeRules(BUG_OVERRIDES).decideStatus({car: 16, bus: 0, truck: 0}, 640, 640)` → `"OK"` · `RULES.decideStatus(...)` เดียวกัน → `"WARN"` |

## BUG-2 · R2 ที่เส้น H ÷ T = 40%

| ข้อ | ค่า |
|---|---|
| กติกาที่ถูก | T ≥ 1 และ H × 100 **>** 40 × T → อย่างน้อย `WARN` · "ถ้าเท่ากับ 40% พอดี สัดส่วนรถใหญ่จะไม่ทำให้เลื่อนระดับ" |
| พฤติกรรมที่ผิด | T ≥ 1 และ H × 100 **≥** 40 × T → `WARN` |
| ค่าขอบ 3 จุด | `c7_b3_t0` (30%) → `OK` (ถูกทั้ง 2 โหมด) · **`c6_b4_t0` (40%) → ถูก `OK` / บั๊ก `WARN`** · `c5_b5_t0` (50%) → `WARN` (ถูกทั้ง 2 โหมด) |
| ผลข้างเคียงที่คาด | ทุกภาพที่ H × 100 = 40 × T พอดีและ R1 ให้ `OK` จะได้ `WARN` เช่น `c3_b2_t0` · `c9_b0_t6` · T = 0 ยังได้ `OK` (ยังต้อง T ≥ 1) |
| Test Case ที่ควรจับได้ | TC-R2-2 |
| ตรวจในหน่วย | `makeRules(BUG_OVERRIDES).decideStatus({car: 6, bus: 4, truck: 0}, 640, 640)` → `"WARN"` · ฉบับถูก → `"OK"` |

## BUG-3 · G6 ที่ P + n = 200

| ข้อ | ค่า |
|---|---|
| กติกาที่ถูก | ชุดปกติรับเมื่อ P + n **≤** 200 · เกิน → 429 + `Retry-After` = max(60, ⌈(P + n − 200) ÷ 8⌉ × 60) · ชุดด่วนไม่ถูกนับและไม่ถูกปฏิเสธ |
| พฤติกรรมที่ผิด | ชุดปกติรับเมื่อ P + n **<** 200 · P + n ≥ 200 → 429 · `Retry-After` ใช้สูตรเดิม (P + n = 200 → max(60, 0) = 60) · ชุดด่วนยังถูกต้อง |
| ค่าขอบ 3 จุด | P + n = 199 → รับ (ถูกทั้ง 2 โหมด) · **P + n = 200 → ถูก รับ / บั๊ก 429 `Retry-After: 60`** · P + n = 201 → 429 `Retry-After: 60` (ถูกทั้ง 2 โหมด) |
| ผลข้างเคียงที่คาด | เติมคิวด้วยชุด 30 × 6 + 20 ไม่ได้ (ชุดสุดท้ายถูกปฏิเสธ) · `telemetry-pending` ค้างที่ 180 · ชุดด่วนยังรับ |
| Test Case ที่ควรจับได้ | TC-G6-2 (ผู้สอน V11: "ค้าง 200 รับ") |
| ตรวจในหน่วย | `BUG_OVERRIDES.g6Check(199, 1, false)` → `{ok: false, http: 429, retry_after: 60}` · ฉบับถูก → `{ok: true, http: 201, retry_after: null}` · `BUG_OVERRIDES.g6Check(150, 49, false)` → ok ทั้ง 2 ฉบับ |

---

## สเปกสำหรับ B07 · `hw/app/web/lib/bug-rules.mjs`

ต้องเป็น override ของฟังก์ชันใน CONTRACT §8.1 (อาร์กิวเมนต์และรูปแบบค่าที่คืนเหมือนฉบับถูกทุกอย่าง) · `active-rules.mjs` ใช้ `makeRules(process.env.BUG_MODE === "1" ? BUG_OVERRIDES : {})` · `decideStatus` เรียก `r1` `r2` ผ่าน object ที่ override แล้ว · ฝั่ง API ส่งชุดเรียก `rules.g6Check` จาก object เดียวกัน

```js
// BUG_MODE=1 only: each override is wrong at exactly one boundary point (see hw/docs/BUGS-SECRET.md).
const total = (a) => a.car + a.bus + a.truck;

export const BUG_OVERRIDES = {
  // BUG-1 · R1: T = 16 returns OK instead of WARN
  r1(answer) {
    const t = total(answer);
    if (t <= 16) return "OK";
    if (t <= 30) return "WARN";
    return "ALERT";
  },
  // BUG-2 · R2: exactly 40% heavy vehicles escalates to WARN
  r2(answer) {
    const t = total(answer);
    const h = answer.bus + answer.truck;
    return t >= 1 && h * 100 >= 40 * t ? "WARN" : null;
  },
  // BUG-3 · G6: P + n = 200 is rejected with 429
  g6Check(pending, n, urgent) {
    if (urgent) return { ok: true, http: 201, retry_after: null };
    if (pending + n < 200) return { ok: true, http: 201, retry_after: null };
    return { ok: false, http: 429, retry_after: Math.max(60, Math.ceil((pending + n - 200) / 8) * 60) };
  },
};
```

ข้อบังคับ:
- export key **3 ตัวพอดี** (`r1` `r2` `g6Check`) · ห้ามแตะกติกาอื่น · Python mirror (`hw/app/ai/eval/rules.py`) ไม่มีบั๊ก
- vector ใน `hw/test/vectors/rules-vectors.json` ทดสอบเฉพาะฉบับถูก (`RULES`) · ทดสอบบั๊กในไฟล์ทดสอบของ B07 เอง (ตาม "ตรวจในหน่วย" ของแต่ละข้อ) โดยไม่ใส่คำอธิบายบั๊กใน CONTRACT หรือไฟล์ที่ B14 อ่าน
- ตรวจหลังเปิด `BUG_MODE=1 docker compose up -d --build`: TC-R1-2 → `OK` · TC-R2-2 → `WARN` · TC-G6-2 → 429 · Test Case อื่นใน `TEST-DATA.md` หัวข้อ 1 ยังได้ผลตามที่คาด ยกเว้นผลข้างเคียงที่ระบุไว้

## ที่มาของการเลือก

- ทั้ง 3 ข้ออยู่ในกลุ่มที่ V17 นับ (R1–R4 · G3–G6) และแต่ละข้อมีข้อทดสอบของผู้สอนที่ตรวจตรงค่าขอบนั้น: V2 ตรวจ `c16_b0_t0` · V3 ตรวจ `c6_b4_t0` · V11 ตรวจ "ค้าง 200 รับ" → `BUG_MODE=1` ไม่ผ่านอย่างน้อย 3 กติกา
- เป็นบั๊กแบบที่เกิดจริงบ่อย: off-by-one ของช่วง (BUG-1) · `>` กับ `≥` (BUG-2) · `≤` กับ `<` ที่เพดาน (BUG-3) · ครอบทั้งกติกาสถานะของภาพ (R) และกติกาการรับงานของระบบ (G)
