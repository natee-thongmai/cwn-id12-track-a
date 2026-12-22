# DATA-CARD · RoadCount (id12 · Track A)

สร้างโดย `hw/app/ai/train/train.py prepare` · tag `hw-12a-d8oh99` · 2026-12-22T04:31:38.998Z

## 1. ที่มา

- Dataset: `Francesco/vehicles-q0x2v` · revision `c8685b5cdb5d505fe9e79286a8c532729bcac470` · แหล่ง `hf`
- ใช้เฉพาะ split `train` → `train` และ `validation` → `val` · **ไม่ดาวน์โหลด/ไม่ใช้ split `test` (966 ภาพ)** · ไม่แตะ `hidden_eval/`
- ใช้ split ตามที่ Dataset กำหนด ไม่สุ่มแบ่งใหม่ · `SEED` (จาก `NONCE`) ใช้เป็น seed ของการเทรน
- ไฟล์ `data/train-00000-of-00001-9656595db06ccb29.parquet` sha256 `b6e081ab603017e13d61ded3270b7c551d1aa6aafc1018af6d723b5216fb1e76`
- ไฟล์ `data/validation-00000-of-00001-ca8cc590e7de3d43.parquet` sha256 `f8af3e1fa193610246da4e0469e932e776aaf8c8186406a01b52c555f6ad4bd1`

## 2. จำนวนภาพ

| split | ภาพ | ที่โจทย์กำหนด | ตรง |
|---|---|---|---|
| train | 2634 | 2634 | ✓ |
| val | 458 | 458 | ✓ |

## 3. จำนวนรถตามคลาส (หลังแปลง 12 → 3 คลาส ตาม `class-map.json`)

| split | car | bus | truck | รวม | เฉลี่ยคัน/ภาพ | สูงสุดคัน/ภาพ | ภาพที่ไม่มีรถ |
|---|---|---|---|---|---|---|---|
| train | 19083 | 1134 | 11688 | 31905 | 12.1 | 41 | 1 |
| val | 4021 | 149 | 2052 | 6222 | 13.6 | 34 | 4 |

## 4. category ดิบ → คลาส

| category | ชื่อ | คลาสที่ใช้ | train | val |
|---|---|---|---|---|
| 0 | vehicles | **ทิ้ง** | 0 | 0 |
| 1 | big bus | bus | 433 | 110 |
| 2 | big truck | truck | 1822 | 648 |
| 3 | bus-l- | bus | 390 | 0 |
| 4 | bus-s- | bus | 120 | 16 |
| 5 | car | car | 19083 | 4021 |
| 6 | mid truck | truck | 359 | 87 |
| 7 | small bus | bus | 191 | 23 |
| 8 | small truck | truck | 3294 | 827 |
| 9 | truck-l- | truck | 1701 | 144 |
| 10 | truck-m- | truck | 2760 | 283 |
| 11 | truck-s- | truck | 1111 | 31 |
| 12 | truck-xl- | truck | 641 | 32 |

category ที่ไม่อยู่ในตารางของโจทย์ (เช่น `0` = `vehicles` ซึ่งเป็นชื่อกลุ่ม) ถูกทิ้ง ไม่นับเป็นเฉลยและไม่ใช้เทรน

## 5. สถานะจากเฉลย (R1–R3 + G7 ไม่ใช้ R4)

| split | OK | WARN | ALERT | R2 เข้า (H > 40%) | R3 เข้า (truck ≥ 8) |
|---|---|---|---|---|---|
| train | 890 | 1416 | 328 | 1344 | 328 |
| val | 188 | 214 | 56 | 154 | 56 |

## 6. ภาพซ้ำ (sha256 ของไฟล์ภาพ)

| ภายใน train | ภายใน val | ข้าม train/val |
|---|---|---|
| 0 กลุ่ม | 0 กลุ่ม | 0 กลุ่ม |

## 7. ขนาดภาพและการแปลง label

- ขนาดภาพ (อ่านจากไฟล์จริง): 640×640 = 3092
- ขนาดใน metadata ไม่ตรงกับไฟล์: 0 ภาพ
- กรอบที่ตัดออกจาก label เพราะกว้างหรือสูง ≤ 0 หลังตัดขอบภาพ: 0 กรอบ (ยังนับในเฉลย)
- label แบบ YOLO: `cls cx cy w h` (normalized) · กรอบ COCO `[x, y, w, h]` ถูกตัดให้อยู่ในภาพก่อนแปลง

## 8. การตัดสินใจ

- ไม่ถ่วงน้ำหนักคลาสเป็นค่าเริ่ม (TRAINING-RECIPE §1) · ดูผลต่อคลาสใน error analysis ของ `COMPARE.md` ก่อน
- ไฟล์ข้อมูลบนเครื่องที่เช่า: `$HW_DATA/images/{train,val}/<id>.jpg` · `labels/…/<id>.txt` · `counts.jsonl` (`truth` ต่อ `id`) · `data.yaml`
