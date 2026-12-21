# สถานะส่งมอบ RoadCount

**ยังส่งมอบไม่ได้**: ผ่าน 115/119, ไม่ผ่าน 3, รอ clean clone 1; GIF 118/119. รอบ blind พบ 2/3 กติกา; หลังเปิดเอกสารยืนยันครบ 3/3 แต่รอบ B ยังไม่ครบ. ไม่มีผล train/evaluation/serving GPU หรือ summary.json จริง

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
| US-22 | FR-07 FR-14 FR-15 FR-16 FR-18 FR-21 FR-22 · — · NFR-03 NFR-05 NFR-06 | TC-LB-1 · TC-FO-1 · TC-NGX-1 · TC-BLD-1 · TC-SYS-1 | ยังไม่ครบ/ดูผลรายข้อ |
| US-23 | FR-05 FR-07 FR-18 · G5 · NFR-07 | TC-G5-1 … TC-G5-6 · TC-OUT-1 | ผ่าน TC ที่ระบุบน mock |
| US-28 (Could) | FR-23 | TC-FLT-1 | ผ่านรอบ 6 หลังแก้ตัวเลือกในสคริปต์ |

| Exit | ผล |
|---|---|
| EX-1 | ไม่ผ่าน: TC-SYS-1 รอ clean clone |
| EX-2 | ไม่ผ่าน: TC-SYS-1 รอรัน และ TC-BUG-1 ไม่ผ่าน |
| EX-3 | ผ่านเชิงตัวเลข: 115/119 = 96.6%; ข้อที่ไม่ผ่านจัดสาเหตุใน TEST-REPORT |
| EX-4 | ยังยืนยันไม่ได้: TC-SYS-1 รอรัน และ TC-BLD-1 รอ commit ส่งมอบ |
| EX-5 | ไม่ผ่าน: GIF 118/119 ขาด TC-SYS-1 |
| EX-6 | ยังยืนยันไม่ได้: snapshot commit และ clone แล้วแต่ offline compose build timeout ก่อน health; 30 ภาพดู TC-G1-4 |
| EX-7 | ผ่าน: TC-ANS-2 และ TC-ANS-3 |
| EX-8 | ไม่ผ่าน: BUG-HUNT แบบ blind 2/3; ตรวจเพิ่มเติมหลังเปิดรายละเอียดยืนยัน 3/3 แต่รอบ B ไม่ครบ |

ผล serving และความแม่นยำยังไม่มีข้อมูลจริง ห้ามตีความผล mock เป็นผล GPU. ชื่อ รหัสพนักงาน ป้ายจริง และ commit ส่งมอบรอเจ้าของกรอก

รอบ 3: TC-SYS-2 ผ่านบน stack เดิม; TC-SEC-2 ไม่ผ่านตาม literal grep ในแผนซึ่งมี false positive (ดู TEST-REPORT); TC-AUTH-1/2/3, TC-G12-3/5/6/7/8 และ TC-TAPI-1 ผ่าน. การตรวจ G6 หลังเปิดรายละเอียดพบ BUG_MODE=1 ตอบ 429 และโหมดปกติตอบ 201; ไม่ใช่ผล blind.


รอบ 4: G4-1/2/4, G5-1..6, G6-1/3/4/5/6, G8-1..10, G9-1/2/4/5/6/8, G10-1..3 และ G11-1/2 ผ่าน 35/35 ในโหมดปกติ พร้อม GIF รายเคส. BUG_MODE=1 รอบ G6 พบ G6-2 ตอบ 429 ที่ควรเป็น 201 และอีกสี่เคสติดขั้นเตรียม; กลับโหมดปกติ G6-1..6 ผ่าน. เป็นการตรวจหลังเปิดรายละเอียดและไม่ได้รันรอบ B ครบ จึง EX-8 ยังไม่ผ่าน. ดูรายละเอียดและข้อจำกัด RU ใน `test/TEST-REPORT.md` และ `test/BUG-HUNT.md`.

รอบ 5: TC-RES-1/2/3, TC-TAPI-2, TC-OUT-1, TC-SEC-1, TC-NGX-1, TC-LB-1, TC-FO-1 และ TC-TEL-1 ผ่านบน mock; TC-FLT-1 และ TC-BLD-1 ไม่ผ่าน ดูสาเหตุและหลักฐานใน `test/TEST-REPORT.md`. ตรวจ G6 ทั้งชุดหลังเปิดเอกสาร ไม่ใช่ blind; BUG_MODE=0 ผ่าน 7/7.

รอบ 6: regression ชุดเดิม 114 ผ่าน 3 ล้มจาก 117; TC-FLT-1 ผ่านเมื่อแก้ตัวเลือกในสคริปต์โดยคงผลคาด, TC-BLD-1 ยังล้มเพราะไม่มี commit จริง, TC-SEC-2 ล้มจาก literal grep. ไม่พบเคสที่เคยผ่านแล้วถอยหลัง. หน้า 403 แสดง footer แล้ว; TC-SYS-1 และ TC-BUG-1 ไม่รันใหม่ ดู `test/TEST-REPORT.md`.
