# สถานะส่งมอบ RoadCount

**ยังส่งมอบไม่ได้**: ผ่าน 117/119, ไม่ผ่าน 2 (TC-SEC-2 แผนผิด, TC-BUG-1 P1); GIF 119/119. clean clone จาก commit `ad37e0e` ขึ้น health 200 ใน 47.7 วินาที (TC-SYS-1 ผ่าน) และ build-stamp แสดง commit จริง (TC-BLD-1 ผ่าน). ที่ขาด: EX-2 และ EX-8 (TC-BUG-1: รอบ blind พบ 2/3 กติกา; หลังเปิดเอกสารยืนยันครบ 3/3 แต่รอบ B ยังไม่ครบ) · เฟส GPU เสร็จแล้ว (2026-12-22): validation `status_agreement` trained 68.6 / baseline 49.6 (+19.0 · เป้า 75 ยังไม่ถึง) · ความจุ c1/c2/c3 = 16/16/64 · Failover N=32 errors_40_90 = 0 · C1 e2e 10/10 · ค่าเช่า $1.527 · รายละเอียดใน `results/train/COMPARE.md` · `results/serving/SERVING.md` · `results/cost.md`

| User Story (Must) | Requirement | Test Case ตามแผน | ผล |
|---|---|---|---|
| US-01 | FR-03 FR-05 · G1 · NFR-05 NFR-07 | TC-SUB-1 · TC-G1-1 … TC-G1-5 | ผ่าน TC ที่ระบุบน mock |
| US-02 | FR-03 · G2 · NFR-07 | TC-G2-1 … TC-G2-7 | ผ่าน TC ที่ระบุบน mock |
| US-03 | FR-03 · G3 · — | TC-G3-1 … TC-G3-4 | ผ่าน TC ที่ระบุบน mock |
| US-04 | FR-06 FR-17 · G4 · — | TC-G4-1 … TC-G4-4 | ผ่านตาม TC ที่ระบุ |
| US-05 | FR-08 FR-18 FR-20 · — · NFR-02 | TC-MOCK-1 · TC-MOCK-2 · TC-ANS-1 … TC-ANS-3 · TC-AI-1 | ผ่าน TC ที่ระบุ (mock และ unit) |
| US-06 | FR-09 · R1 G7 · — | TC-R1-1 … TC-R1-6 | ผ่าน TC ที่ระบุบน mock |
| US-07 | FR-09 · R2 G7 · — | TC-R2-1 … TC-R2-5 | ผ่าน TC ที่ระบุบน mock |
| US-08 | FR-09 · R3 G7 · — | TC-R3-1 … TC-R3-4 | ผ่าน TC ที่ระบุบน mock |
| US-09 | FR-04 FR-09 · R4 G7 · — | TC-R4-1 … TC-R4-6 | ผ่าน TC ที่ระบุบน mock |
| US-10 | FR-09 · G7 · — | TC-PRI-1 · TC-PRI-2 · TC-R3-4 | ผ่านเฉพาะ TC ที่ระบุ |
| US-11 | FR-11 · G8 G12 · NFR-06 | TC-G8-1 … TC-G8-10 | ผ่านตาม TC ที่ระบุ |
| US-12 | FR-12 · G9 · NFR-08 | TC-G9-1 … TC-G9-8 | ผ่านตาม TC ที่ระบุ |
| US-13 | FR-12 · G10 · — | TC-G10-1 … TC-G10-3 | ผ่านตาม TC ที่ระบุ |
| US-14 | FR-13 · G11 · — | TC-G11-1 · TC-G11-2 | ผ่านตาม TC ที่ระบุ |
| US-15 | FR-01 FR-02 FR-10 · G12 · NFR-04 | TC-G12-1 · TC-G12-5 · TC-G12-6 | ผ่าน |
| US-16 | FR-01 FR-02 FR-10 · G12 · NFR-04 | TC-G12-2 | ผ่าน |
| US-17 | FR-01 FR-02 FR-14 · G12 · NFR-04 | TC-G12-3 · TC-G12-4 · TC-G12-8 · TC-TEL-1 | ผ่าน TC ที่ระบุบน mock |
| US-18 | FR-03 FR-17 · G6 · — | TC-G6-1 … TC-G6-7 | ผ่านตาม TC ที่ระบุ |
| US-19 | FR-21 FR-22 · — · NFR-01 NFR-05 | TC-G1-4 · TC-AI-5 | ผ่านเฉพาะ TC ที่ระบุ |
| US-20 | FR-19 FR-20 FR-21 · R1 R2 R3 G7 · NFR-02 NFR-09 NFR-10 | TC-AI-1 … TC-AI-3 · TC-BUG-1 | ยังไม่ครบ; TC-BUG-1 ไม่ผ่าน |
| US-21 | FR-07 · — · NFR-04 | TC-SEC-1 · TC-AI-4 | ผ่าน TC ที่ระบุบน mock |
| US-22 | FR-07 FR-14 FR-15 FR-16 FR-18 FR-21 FR-22 · — · NFR-03 NFR-05 NFR-06 | TC-LB-1 · TC-FO-1 · TC-NGX-1 · TC-BLD-1 · TC-SYS-1 | ผ่านทั้ง 5 บน mock (SYS-1/BLD-1 ใน clean clone รอบ 7) |
| US-23 | FR-05 FR-07 FR-18 · G5 · NFR-07 | TC-G5-1 … TC-G5-6 · TC-OUT-1 | ผ่าน TC ที่ระบุบน mock |
| US-28 (Could) | FR-23 | TC-FLT-1 | ผ่านรอบ 6 หลังแก้ตัวเลือกในสคริปต์ |

| Exit | ผล |
|---|---|
| EX-1 | ผ่านเชิงนับ: 119/119 มีผล (TC-SYS-1 รันรอบ 7); รอบ A รันเป็นหลายรอบย่อย ไม่ตามลำดับ RU เดียว |
| EX-2 | ไม่ผ่าน: P1 56/57 · TC-BUG-1 ไม่ผ่าน (TC-SYS-1 ผ่านแล้ว) |
| EX-3 | ผ่าน: 117/119 = 98.3% (≥95%); ข้อที่ไม่ผ่าน 2 ข้อจัดสาเหตุครบใน TEST-REPORT |
| EX-4 | ผ่าน: ข้อบกพร่องเว็บที่เปิดอยู่ 0 (TC-FLT-1 ปิดรอบ 6, TC-BLD-1 ปิดรอบ 7); TC-SEC-2 เป็นแผนผิด TC-BUG-1 เป็นการรันไม่ครบ ไม่ใช่ข้อบกพร่องเว็บ |
| EX-5 | ผ่าน: GIF 119/119 ตรวจแล้วกว้าง 960 px · 10 fps · ≤3 MB (TC-BUG-1 เป็นฉาก G6-2) |
| EX-6 | ผ่าน: clean clone health 200 ใน 47.7 วินาที (ไม่ใช้ layer cache 105 วินาที) ≤600; TC-G1-4 ผ่าน |
| EX-7 | ผ่าน: TC-ANS-2 และ TC-ANS-3 |
| EX-8 | ไม่ผ่าน: BUG-HUNT แบบ blind 2/3; ตรวจเพิ่มเติมหลังเปิดรายละเอียดยืนยัน 3/3 แต่รอบ B ไม่ครบ |

ผล serving และความแม่นยำมาจากเครื่อง GPU จริง ดู `results/train/COMPARE.md` `results/serving/SERVING.md` `results/cost.md` (ผล mock ของ TEST-REPORT ไม่ใช่ผล GPU). ชื่อ รหัสพนักงาน ป้ายจริง และ commit ส่งมอบรอเจ้าของกรอก

รอบ 3: TC-SYS-2 ผ่านบน stack เดิม; TC-SEC-2 ไม่ผ่านตาม literal grep ในแผนซึ่งมี false positive (ดู TEST-REPORT); TC-AUTH-1/2/3, TC-G12-3/5/6/7/8 และ TC-TAPI-1 ผ่าน. การตรวจ G6 หลังเปิดรายละเอียดพบ BUG_MODE=1 ตอบ 429 และโหมดปกติตอบ 201; ไม่ใช่ผล blind.


รอบ 4: G4-1/2/4, G5-1..6, G6-1/3/4/5/6, G8-1..10, G9-1/2/4/5/6/8, G10-1..3 และ G11-1/2 ผ่าน 35/35 ในโหมดปกติ พร้อม GIF รายเคส. BUG_MODE=1 รอบ G6 พบ G6-2 ตอบ 429 ที่ควรเป็น 201 และอีกสี่เคสติดขั้นเตรียม; กลับโหมดปกติ G6-1..6 ผ่าน. เป็นการตรวจหลังเปิดรายละเอียดและไม่ได้รันรอบ B ครบ จึง EX-8 ยังไม่ผ่าน. ดูรายละเอียดและข้อจำกัด RU ใน `test/TEST-REPORT.md` และ `test/BUG-HUNT.md`.

รอบ 5: TC-RES-1/2/3, TC-TAPI-2, TC-OUT-1, TC-SEC-1, TC-NGX-1, TC-LB-1, TC-FO-1 และ TC-TEL-1 ผ่านบน mock; TC-FLT-1 และ TC-BLD-1 ไม่ผ่าน ดูสาเหตุและหลักฐานใน `test/TEST-REPORT.md`. ตรวจ G6 ทั้งชุดหลังเปิดเอกสาร ไม่ใช่ blind; BUG_MODE=0 ผ่าน 7/7.

รอบ 6: regression ชุดเดิม 114 ผ่าน 3 ล้มจาก 117; TC-FLT-1 ผ่านเมื่อแก้ตัวเลือกในสคริปต์โดยคงผลคาด, TC-BLD-1 ยังล้มเพราะไม่มี commit จริง, TC-SEC-2 ล้มจาก literal grep. ไม่พบเคสที่เคยผ่านแล้วถอยหลัง. หน้า 403 แสดง footer แล้ว; TC-SYS-1 และ TC-BUG-1 ไม่รันใหม่ ดู `test/TEST-REPORT.md`.

รอบ 7: clean clone จาก commit `ad37e0e` ใน `/tmp` (ไม่แตะ Git จริง ไม่ push): TC-SYS-1 ผ่าน (up 42.5 วิ + health 5.2 วิ = 47.7 วิ; วัดเสริมแบบ `--no-cache` 105 วิ), TC-BLD-1 ผ่าน (ทุกหน้ารวม 403 แสดง `ad37e0e`), regression บน stack จาก clone ผ่าน 117/118 ล้ม TC-SEC-2 เหมือนเดิม ไม่มีเคสถอยหลัง. ปิด stack และลบ clone แล้ว. ดู `test/TEST-REPORT.md` หัวข้อรอบ 7 และ `test/evidence/round7/`.
