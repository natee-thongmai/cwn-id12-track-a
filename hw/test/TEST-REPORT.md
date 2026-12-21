# รายงานทดสอบ

รวมถึงรอบ 7 (clean clone จาก commit `ad37e0e`): ผ่าน 117, ไม่ผ่าน 2 (TC-SEC-2, TC-BUG-1) จาก 119 TC; GIF 119/119 · ผลรายข้อที่ใช้คือผลล่าสุดของแต่ละข้อ ดูหัวข้อรอบ 7 ท้ายไฟล์

รัน unit/script ขณะ BUG_MODE=1 แต่เป็นฟังก์ชันและสคริปต์แยก ไม่เรียก active-rules ของเว็บ; เคสเว็บรัน BUG_MODE=0. รอบ A ไม่ครบตามลำดับ RU ในแผน จึงเป็นผลบางส่วนเท่านั้น. สแนปช็อต clone รอบก่อนมีบันทึก up 121 วินาทีและ health 200 อีก 5 วินาทีใน `evidence/sys/sys1-previous-run.log` แต่ไม่มีผล TC-SYS-1 ตามสคริปต์หรือหลักฐานยืนยัน clone จาก commit ส่งมอบ (repository ยังไม่มี commit); จึงยังไม่ถือว่าผ่าน clean clone. ไม่มีการแก้ไฟล์บล็อกอื่น

รอบ 3: TC-SYS-2 ผ่านบน stack เดิมหลังแก้สคริปต์ให้ใช้ `docker compose port web 3430`; TC-SEC-2 ยังไม่ผ่านเพราะแผนกำหนด literal grep ให้เป็นศูนย์ แต่ชน identifier และเอกสารจริง รวมผลอ้างตัวเอง 115 รายการ จัดเป็น **แผนผิด/เกณฑ์กำกวม** ไม่ใช่หลักฐานว่าพบความลับ; สคริปต์แก้ไม่แสดงเนื้อหาที่อาจเป็นความลับและตรวจ token-shaped เพิ่มได้ 0 แต่ยังรักษาเกณฑ์ literal เดิม จึงไม่อ้างว่าผ่านหรือตรวจความลับครบทุกชนิด. หลักฐาน `evidence/round3/` และ `evidence/sys/TC-SEC-2.txt`.

สร้าง snapshot ใน `.local/round3-snapshot` ด้วย git init/add/commit (`a794d8b`) และ clone `.local/round3-clean` โดยไม่แตะ Git ของ repo จริง; compose up --build ใช้ overlay ปิดเครือข่าย build และ `--pull never` ติด `npm install` จน timeout 60 วินาที (`evidence/sys/round3-compose.log`); ไม่ได้ health หรือรัน TC-SYS ทั้งคู่ใน clone จึง **TC-SYS-1 ยังไม่ยืนยัน**. TC-SYS-2 ที่ผ่านเป็น stack เดิมเท่านั้น ไม่ใช่ clean clone. ไม่มีการแก้ไฟล์บล็อกอื่น.

รอบ 3 เพิ่ม TC-AUTH-1/2/3, TC-G12-3/5/6/7/8 และ TC-TAPI-1 ผ่านทั้ง 9; ครั้งแรก TC-G12-8 ล้มจากสคริปต์บันทึก console หลัง navigate และผ่านหลังแก้ (`evidence/round3-access2`, `round3-access3`). เคสอื่นที่ยังไม่มีสคริปต์ยังไม่รัน ไม่จัดเป็นบั๊กเว็บ. TC-BUG-1 ยังไม่ผ่าน: รอบ blind พบ 2/3 และรอบ B ไม่ครบ แม้ตรวจ G6 หลังเปิดรายละเอียดซ้ำแล้วพบความต่างครบ 3 กติกา.

| TC | P | ผล | สาเหตุ/หมายเหตุ | GIF |
|---|---|---|---|---|
| TC-R1-1 | P1 | ผ่าน | — | มี |
| TC-R1-2 | P1 | ผ่าน | — | มี |
| TC-R1-3 | P1 | ผ่าน | — | มี |
| TC-R1-4 | P1 | ผ่าน | — | มี |
| TC-R1-5 | P1 | ผ่าน | — | มี |
| TC-R1-6 | P1 | ผ่าน | — | มี |
| TC-R2-1 | P1 | ผ่าน | — | มี |
| TC-R2-2 | P1 | ผ่าน | — | มี |
| TC-R2-3 | P1 | ผ่าน | — | มี |
| TC-R3-1 | P1 | ผ่าน | — | มี |
| TC-R3-2 | P1 | ผ่าน | — | มี |
| TC-R3-3 | P1 | ผ่าน | — | มี |
| TC-R4-1 | P1 | ผ่าน | — | มี |
| TC-R4-2 | P1 | ผ่าน | — | มี |
| TC-R4-3 | P1 | ผ่าน | — | มี |
| TC-PRI-1 | P1 | ผ่าน | — | มี |
| TC-MOCK-1 | P1 | ผ่าน | — | มี |
| TC-R2-4 | P3 | ผ่าน | — | มี |
| TC-R2-5 | P3 | ผ่าน | — | มี |
| TC-R3-4 | P3 | ผ่าน | — | มี |
| TC-R4-4 | P3 | ผ่าน | — | มี |
| TC-R4-5 | P3 | ผ่าน | — | มี |
| TC-R4-6 | P3 | ผ่าน | — | มี |
| TC-PRI-2 | P3 | ผ่าน | — | มี |
| TC-MOCK-2 | P2 | ผ่าน | — | มี |
| TC-MOCK-3 | P3 | ผ่าน | — | มี |
| TC-ANS-1 | P2 | ผ่าน | — | มี |
| TC-ANS-2 | P2 | ผ่าน | — | มี |
| TC-ANS-3 | P2 | ผ่าน | — | มี |
| TC-SUB-1 | P2 | ผ่าน | — | มี |
| TC-G1-1 | P1 | ผ่าน | — | มี |
| TC-G1-2 | P2 | ผ่าน | — | มี |
| TC-G1-3 | P2 | ผ่าน | — | มี |
| TC-G1-4 | P1 | ผ่าน | — | มี |
| TC-G1-5 | P1 | ผ่าน | — | มี |
| TC-G2-1 | P2 | ผ่าน | — | มี |
| TC-G2-2 | P1 | ผ่าน | — | มี |
| TC-G2-3 | P1 | ผ่าน | — | มี |
| TC-G2-4 | P1 | ผ่าน | — | มี |
| TC-G2-5 | P2 | ผ่าน | — | มี |
| TC-G2-6 | P2 | ผ่าน | — | มี |
| TC-G2-7 | P2 | ผ่าน | — | มี |
| TC-G3-1 | P2 | ผ่าน | — | มี |
| TC-G3-2 | P1 | ผ่าน | — | มี |
| TC-G3-3 | P1 | ผ่าน | — | มี |
| TC-G3-4 | P2 | ผ่าน | — | มี |
| TC-G4-1 | P1 | ผ่าน | รอบ 4 | มี |
| TC-G4-2 | P1 | ผ่าน | รอบ 4 | มี |
| TC-G4-3 | P1 | ผ่าน | — | มี |
| TC-G4-4 | P1 | ผ่าน | รอบ 4 | มี |
| TC-G5-1 | P1 | ผ่าน | รอบ 4 | มี |
| TC-G5-2 | P2 | ผ่าน | รอบ 4 | มี |
| TC-G5-3 | P1 | ผ่าน | รอบ 4 | มี |
| TC-G5-4 | P1 | ผ่าน | รอบ 4 | มี |
| TC-G5-5 | P2 | ผ่าน | รอบ 4 | มี |
| TC-G5-6 | P3 | ผ่าน | รอบ 4 | มี |
| TC-G6-1 | P1 | ผ่าน | รอบ 4 | มี |
| TC-G6-2 | P1 | ผ่าน | — | มี |
| TC-G6-3 | P1 | ผ่าน | รอบ 4 | มี |
| TC-G6-4 | P2 | ผ่าน | รอบ 4 | มี |
| TC-G6-5 | P1 | ผ่าน | รอบ 4 | มี |
| TC-G6-6 | P3 | ผ่าน | รอบ 4 | มี |
| TC-G6-7 | P2 | ผ่าน | — | มี |
| TC-G8-1 | P1 | ผ่าน | รอบ 4 | มี |
| TC-G8-2 | P1 | ผ่าน | รอบ 4 | มี |
| TC-G8-3 | P1 | ผ่าน | รอบ 4 | มี |
| TC-G8-4 | P2 | ผ่าน | รอบ 4 | มี |
| TC-G8-5 | P2 | ผ่าน | รอบ 4 | มี |
| TC-G8-6 | P2 | ผ่าน | รอบ 4 | มี |
| TC-G8-7 | P3 | ผ่าน | รอบ 4 | มี |
| TC-G8-8 | P1 | ผ่าน | รอบ 4 | มี |
| TC-G8-9 | P2 | ผ่าน | รอบ 4 | มี |
| TC-G8-10 | P3 | ผ่าน | รอบ 4 | มี |
| TC-G10-1 | P1 | ผ่าน | รอบ 4 | มี |
| TC-G10-2 | P1 | ผ่าน | รอบ 4 | มี |
| TC-G10-3 | P1 | ผ่าน | รอบ 4 | มี |
| TC-G9-1 | P1 | ผ่าน | รอบ 4 | มี |
| TC-G9-2 | P1 | ผ่าน | รอบ 4 | มี |
| TC-G9-3 | P2 | ผ่าน | รอบ 3 | มี |
| TC-G9-4 | P2 | ผ่าน | รอบ 4 | มี |
| TC-G9-5 | P2 | ผ่าน | รอบ 4 | มี |
| TC-G9-6 | P3 | ผ่าน | รอบ 4 | มี |
| TC-G9-7 | P2 | ผ่าน | — | มี |
| TC-G9-8 | P2 | ผ่าน | รอบ 4 | มี |
| TC-G11-1 | P1 | ผ่าน | รอบ 4 | มี |
| TC-G11-2 | P2 | ผ่าน | รอบ 4 | มี |
| TC-AUTH-1 | P1 | ผ่าน | รอบ 3 | มี |
| TC-AUTH-2 | P1 | ผ่าน | รอบ 3 | มี |
| TC-AUTH-3 | P3 | ผ่าน | รอบ 3 | มี |
| TC-G12-1 | P1 | ผ่าน | รอบ 3 | มี |
| TC-G12-2 | P1 | ผ่าน | รอบ 3 | มี |
| TC-G12-3 | P1 | ผ่าน | รอบ 3 | มี |
| TC-G12-4 | P1 | ผ่าน | รอบ 3 | มี |
| TC-G12-5 | P1 | ผ่าน | รอบ 3 | มี |
| TC-G12-6 | P2 | ผ่าน | รอบ 3 | มี |
| TC-G12-7 | P2 | ผ่าน | รอบ 3 | มี |
| TC-G12-8 | P2 | ผ่าน | รอบ 3 | มี |
| TC-SYS-1 | P1 | ผ่าน | รอบ 7: clone `ad37e0e` → up --build 42.5 วิ + health 200 อีก 5.2 วิ = 47.7 วิ (≤600); git status ว่าง | มี |
| TC-SYS-2 | P2 | ผ่าน | รอบ 7 บน stack จาก clean clone | มี |
| TC-BLD-1 | P2 | ผ่าน | รอบ 7: ทุกหน้ารวม 403 แสดง `ad37e0e` ตรง HEAD ของ clone (อ่านจาก `/repo-git`, `GIT_COMMIT` ว่าง) | มี |
| TC-RES-1 | P2 | ผ่าน | รอบ 5; mock stack เดิม | มี |
| TC-RES-2 | P2 | ผ่าน | รอบ 5; mock stack เดิม | มี |
| TC-RES-3 | P2 | ผ่าน | รอบ 5; mock stack เดิม | มี |
| TC-TAPI-1 | P2 | ผ่าน | รอบ 3 | มี |
| TC-TAPI-2 | P2 | ผ่าน | รอบ 5; mock stack เดิม | มี |
| TC-OUT-1 | P2 | ผ่าน | รอบ 5; mock stack เดิม | มี |
| TC-SEC-1 | P2 | ผ่าน | รอบ 5; mock stack เดิม | มี |
| TC-SEC-2 | P2 | ไม่ผ่าน | แผนผิด: literal grep ชนข้อความปกติและไฟล์ผลของตัวเอง; รอบ 7 ผลเดิม | มี |
| TC-NGX-1 | P2 | ผ่าน | รอบ 5; mock stack เดิม | มี |
| TC-LB-1 | P1 | ผ่าน | รอบ 5; mock stack เดิม | มี |
| TC-FO-1 | P1 | ผ่าน | รอบ 5; mock stack เดิม | มี |
| TC-TEL-1 | P2 | ผ่าน | รอบ 5; mock stack เดิม | มี |
| TC-FLT-1 | P3 | ผ่าน | รอบ 6 ตรวจ data-testid และกรอง ALERT แล้วกลับทุกสถานะ | มี |
| TC-BUG-1 | P1 | ไม่ผ่าน | สคริปต์/การรันไม่ครบ: blind 2/3; หลังเปิดเอกสารรวมได้ 3/3 แต่รอบ B ไม่ครบ; ดู BUG-HUNT | มี (ฉาก G6) |
| TC-AI-1 | P2 | ผ่าน | — | มี |
| TC-AI-2 | P2 | ผ่าน | — | มี |
| TC-AI-3 | P2 | ผ่าน | — | มี |
| TC-AI-4 | P2 | ผ่าน | — | มี |
| TC-AI-5 | P2 | ผ่าน | — | มี |

รอบ 3 เพิ่ม TC-G12-1/2/4 และ TC-G9-3 ผ่าน; TC-G12-4 ครั้งแรกเตรียมข้อมูลได้ ERROR เนื่องจาก mock ตอบ 502 หลังสลับบริการ จากนั้นสร้าง mock containers ใหม่และรันผ่าน (`evidence/round3-isolation*`). การตรวจ G12-1/2 รันซ้ำหลังเพิ่มข้อยืนยันผล OK ของข้อมูลเตรียม.


## รอบ 4 · กลุ่ม G4–G11

`e2e/tests/08-round4.spec.mjs` รัน 35 เคสใน BUG_MODE=0 ผ่าน 35/35 (`evidence/round4/results.json`); ยืนยัน G5-4, G9-2, G11-1/2 เพิ่มหลังเพิ่มข้อยืนยัน (`evidence/round4-recheck2/results.json`) ผ่าน 4/4 และ G9-8 ผ่านซ้ำหลังตรวจจำนวนแถววันที่เลือก. มี GIF สำหรับทั้ง 35 เคสใน `hw/evidence/gif/` (960 px, 10 fps, ไม่เกิน 3 MiB); ดู metadata `gif-manifest.json`. G5 ใช้ poll 100 ms เก็บ seq ก่อนจบและผูก request ID สามครั้งกับ access log; G6 เตรียมแยกแต่ละเคส; เคสรายงานใช้ข้อมูลตามแผนโดยเตรียมซ้ำแบบแยกเคสแทนการใช้ RU-REP-U2 ร่วมกัน จึงไม่อ้างว่ารันตามลำดับ RU ทั้งหมด. GIF บางเคสแสดงผลหลัง setup ที่ทำใน beforeAll; ผลดิบและสคริปต์เป็นหลักฐานขั้นเตรียมประกอบ.

BUG_MODE=1 รอบนี้รันเฉพาะ G6: G6-1 ผ่าน, G6-2 คาด 201 ได้ 429, G6-3/4/5/6 ติดขั้นเตรียม P=200 เพราะถูกปฏิเสธ 429 ก่อนถึงขั้นตรวจของเคส; กลับ BUG_MODE=0 รัน G6-1..6 ผ่านทั้งหมด (`evidence/bughunt/round4-B/`, `round4-C/`). ความต่าง G6 เป็นการตรวจหลังเปิดรายละเอียดบั๊กแล้ว ไม่ใช่ blind. ไม่ได้แก้ไฟล์ของบล็อกอื่นและไม่พบข้อบกพร่องเว็บโหมดปกติจาก 35 เคสนี้. ผล TC-SEC-2 และ TC-BUG-1 ยังคงเดิม; เคสโครงสร้าง 13 ข้อยังไม่รันตามขอบเขตรอบนี้.


## รอบ 5 · โครงสร้างและ G6

`e2e/tests/09-round5.spec.mjs`: ผ่าน TC-RES-1/2/3, TC-TAPI-2, TC-OUT-1, TC-SEC-1, TC-NGX-1, TC-LB-1, TC-FO-1 และ TC-TEL-1 บน stack เดิม (NGINX + mock-ai). TC-RES-1 ครั้งแรกเตรียมเร็วเกินขีดคิว 200 จึงได้ 429; แก้สคริปต์ให้รอแต่ละชุดจบโดยไม่เปลี่ยนผลคาดและรันใหม่ผ่าน 300 แถว (`evidence/round5-res-retry/results.json`). TC-SEC-1 ได้ 401/401/200 โดยไม่พิมพ์ key; failover และ load balancing ตรวจเฉพาะ mock ไม่ยืนยัน GPU หรือ Vast จริง.

TC-FLT-1 **เว็บผิด**: หน้าผลไม่มีตัวควบคุมกรองสถานะตาม FR-23; ตรวจซ้ำด้วย role combobox และตรวจ DOM/source แล้วไม่พบตัวกรอง (`evidence/round5-res-retry/`). เป็นข้อบกพร่องเปิด ควรแก้โดยเพิ่มตัวกรอง; วิธีเลี่ยงอ่านแถวทั้งหมดด้วยตา. TC-BLD-1 **เว็บผิดและสภาพแวดล้อมส่งมอบยังไม่พร้อม**: stack ไม่มี commit ส่งมอบจึงแสดง `unknown` แทน hash; ตรวจหน้า 403 แยกพบ footer มีอยู่แต่ข้อความว่าง (`evidence/round5/TC-BLD-1-403.json`). ควรมี commit ส่งมอบจริงและแก้หน้า 403 ให้แสดง stamp; วิธีเลี่ยงอ่านข้อมูล `/api/build` สำหรับหน้า 403. ทั้งสองกรณีจัดระดับกลางชั่วคราว; ไม่แก้ไฟล์บล็อกอื่น.

TC-SEC-2 ยังไม่ผ่านจากแผน/เกณฑ์ literal ที่ชนข้อความปกติ ไม่ใช่ข้อยืนยันว่าพบความลับ; TC-BUG-1 ไม่ผ่านจากการรันรอบ B ไม่ครบ (สคริปต์/การดำเนินการทดสอบ). TC-SYS-1 รอ clean clone ตามคำสั่งรอบนี้ ไม่ถือเป็นผลผ่านหรือล้ม; ผล GPU และ Vast ไม่ได้รัน. ไม่มีการแก้ไฟล์ของบล็อกอื่น.

BUG_MODE=1 รอบ 5 รัน G6-1..7 ครบเป็นรายการ: G6-1 และ unit G6-7 ผ่าน, G6-2 คาด 201 ได้ 429; G6-3..6 ติด setup P=200 (429) จึงยังไม่ถึง assertion ปลายทาง. G6-7 เรียก `rules.mjs` โดยตรง ไม่ใช่ active override. BUG_MODE=0 รอบ C ผ่าน G6-1..7 ทั้ง 7. หลักฐาน `evidence/bughunt/round5-B/`, `round5-C/` และ `BUG-HUNT.md`; ไม่ใช่ blind. GIF TC-BUG-1 แสดงเฉพาะฉาก G6-2 ไม่ใช่หลักฐานครอบคลุมทั้ง bug hunt.


## รอบ 6 · regression หลังแก้เว็บ

สร้าง image จาก `rc12a-web:latest` ที่มี dependencies อยู่แล้ว โดย copy โค้ดปัจจุบันและ `npm run build` ด้วย `--network none` (`evidence/round6/Dockerfile.offline`, `build-offline.log`); Dockerfile ปกติที่ปิดเครือข่ายติดขั้น npm install จึงหยุด ไม่ใช่ clean clone. `BUG_MODE=0` และ health 200 บน stack สร้างใหม่; ไม่ได้ใช้ GPU หรือชุดลับ.

รัน Playwright ทุกเคสที่มี ยกเว้น TC-SYS-1 ตามคำสั่ง: **114 ผ่าน 3 ไม่ผ่าน จาก 117** (`evidence/round6/results.json`, `run.log`): TC-SEC-2, TC-FLT-1, TC-BLD-1. TC-BUG-1 ไม่มีในชุดนี้และคงผลรอบก่อน. ไม่มีเคสที่เคยผ่านแล้วล้มในการรันนี้. กลุ่ม TC-RES-3 ตรวจ data attributes ของ result-row, TC-LB-1/FO-1 ตรวจ upstream และกลุ่มรายงานตรวจค่า report; ไม่อ้างว่าครอบคลุมทุก attribute ในทุกสถานะ.

TC-FLT-1 ครั้งแรก **สคริปต์ผิด**: `ALERT` กรองเหลือหนึ่งแถวถูกต้อง แต่สคริปต์เลือกค่า option ว่างเมื่อกลับทั้งหมด ขณะที่เว็บใช้ `ALL` และแผนระบุเพียงให้กลับเป็นทั้งหมด. เปลี่ยนการเลือกเป็น label `ทุกสถานะ` และตรวจ `results-status-filter` โดยตรง โดยไม่เปลี่ยนผลคาด 3 → 1 ALERT → 3; รันซ้ำผ่าน (`evidence/round6-filter/results.json`, `evidence/round6/filter-retest.log`, `../evidence/gif/TC-FLT-1.gif`).

TC-BLD-1 ยังไม่ผ่าน: คาด commit 7 ตัวอักษร hex แต่ได้ `unknown` เพราะไม่มี commit ส่งมอบและไม่ได้กำหนด GIT_COMMIT; การรันหยุดที่หน้า login จึงไม่ได้ตรวจทุกหน้าในเคสนี้. ตรวจหน้า 403 แยกได้ HTTP 403 และ footer แสดง tag, mode, commit และ UTC พร้อม data attributes (`evidence/round6/TC-BLD-1-403.json`, `../evidence/gif/TC-BLD-403.gif`); บั๊ก footer ว่างเดิมปิดแล้ว แต่ยังยืนยัน stamp กับ commit จริงไม่ได้ (`../evidence/gif/TC-BLD-1.gif`). TC-SEC-2 ยังล้มตาม literal grep ซึ่งมี false positives ตามบันทึกรอบก่อน ไม่ใช่ข้อยืนยันว่าพบความลับ. TC-SYS-1 รอ network และ clean clone; TC-BUG-1 ไม่รันใหม่ในรอบนี้.

## รอบ 7 · clean clone จาก commit ส่งมอบ

**TC-SYS-1 ผ่าน.** ทำตามแผน: `git clone /workspace/final-hw/track-a /tmp/clean-clone-r7` (HEAD `ad37e0e` · ไม่แตะ Git ของ repo จริง ไม่มี remote ไม่ push) → `cd hw/app && cp .env.example .env && docker compose up -d --build` → poll `GET /api/health` ทุก 5 วินาที. คำสั่ง up จบใน **42.5 วินาที**, health ตอบ 200 `{"status":"ok"}` อีก **5.2 วินาที** หลังจากนั้น รวมตั้งแต่สั่ง up ถึง health 200 = **47.7 วินาที** (≤ 600); `git status --porcelain` ใน clone ว่าง (`.env` ถูก ignore). หลักฐาน `evidence/sys/TC-SYS-1.json`, `evidence/round7/sys-results.json`, `../evidence/gif/TC-SYS-1.gif`. ข้อจำกัด: เครื่องนี้มี Docker layer cache จากรอบก่อน; จึงวัดเสริมด้วย `docker compose build --no-cache` แล้ว `up -d` ได้ build 92 วินาที และนับถึง health 200 รวม **105 วินาที** (`evidence/round7/sys1-nocache.log`); base image (node, postgres, nginx) อยู่ในเครื่องแล้ว ไม่ได้วัดเวลา pull. ใช้ `-p rc12a-clone` เพราะชื่อ project ตั้งต้นจากโฟลเดอร์ (`app`) ชน image `app-web` ของโปรเจกต์อื่นในเครื่องนี้ (ไม่ได้แก้ไฟล์ใน clone). spec `e2e/tests/01-sys.spec.mjs` (ไฟล์ของ B14) แก้ safety check ให้ยอมให้ clone อยู่ใต้ `os.tmpdir()` นอกเหนือจาก `.local/`; ผลคาดไม่เปลี่ยน.

**TC-BLD-1 ผ่าน.** รันใน regression บน stack จาก clone และเก็บข้อความ stamp แยก (`evidence/round7/TC-BLD-1-stamps.json`): `/login` `/submit` `/results` `/report` `/telemetry` (admin1, 200) และ `/telemetry` ของ staff1 (403) แสดง `hw-12a-xxxxxx · mock · ad37e0e · <UTC>Z` และ `data-commit="ad37e0e"` ตรง `git rev-parse --short=7 HEAD` ของ clone; เวลา UTC ห่างเวลาเครื่องทดสอบ < 1 วินาที. web อ่าน commit จาก `.git` ที่ mount เป็น `/repo-git` ตาม CONTRACT §2 (`GIT_COMMIT` ว่าง) จึงไม่ต้องส่ง GIT_COMMIT และไม่พบข้อบกพร่องของเว็บ/compose. ผลล้มรอบก่อนมาจาก repo ที่ยังไม่มี commit ไม่ใช่โค้ด; ข้อบกพร่อง footer 403 ว่างปิดตั้งแต่รอบ 6. `STUDENT_TAG` ยังเป็นค่า placeholder `hw-12a-xxxxxx` จาก `.env.example` (รอเจ้าของใส่ nonce จริง) ซึ่งเข้ารูปแบบที่แผนกำหนด.

**Regression บน stack จาก clone:** ทุก spec 02–09 (116 เคส) ผ่าน 115 ไม่ผ่าน 1 (TC-SEC-2); รวม TC-SYS-1/2 = 118 เคส ผ่าน 117 (`evidence/round7/results.json`, `run.log`). เทียบรอบ 6 (stack เดิม 117 เคส: ผ่าน 114 ล้ม TC-SEC-2, TC-FLT-1, TC-BLD-1): ไม่มีเคสที่เคยผ่านแล้วล้ม; TC-FLT-1 ผ่านต่อเนื่องจากการแก้สคริปต์รอบ 6; TC-BLD-1 เปลี่ยนเป็นผ่าน. ผลบน clone ตรงกับของเดิม. TC-SEC-2 ล้มเหมือนเดิมจาก literal grep (รวมบรรทัดในไฟล์ผล `evidence/sys/TC-SEC-2.txt` ที่เทสต์เขียนเอง) จัดเป็น **แผนผิด** ไม่ใช่หลักฐานว่าพบความลับ. TC-BUG-1 ไม่อยู่ในขอบเขตรอบนี้และคงผลไม่ผ่าน. สร้าง GIF ใหม่จากวิดีโอรอบ 7 ทั้ง 118 เคส; ตรวจทั้ง 119 ไฟล์ว่ากว้าง 960 px, frame 100 ms (10 fps), ≤ 3 MB ครบ (`evidence/round7/gif.log`).

ปิดงาน: `docker compose -p rc12a-clone down -v --rmi local` แล้วลบ `/tmp/clean-clone-r7`; เปิด stack `rc12a` เดิมกลับตามสภาพก่อนเริ่ม. ไม่ใช้ GPU ไม่แตะชุดลับ ไม่แก้ไฟล์ของบล็อกอื่น.
