# ตรวจ rubric

สถานะด้านล่างเป็นการตรวจความพร้อมหลักฐาน ไม่ใช่การให้คะแนน; ผลจริงและข้อจำกัดดู TEST-REPORT และ DELIVERY

| รหัส | ไฟล์ | วิธีตรวจ | ผล |
|---|---|---|---|
| A1 | hw/docs/ | เทียบเงื่อนไข A1 ใน RUBRIC กับหลักฐาน | ยังไม่ยืนยัน |
| A2a | hw/docs/ | เทียบเงื่อนไข A2a ใน RUBRIC กับหลักฐาน | ยังไม่ยืนยัน |
| A2b | hw/docs/ | เทียบเงื่อนไข A2b ใน RUBRIC กับหลักฐาน | ยังไม่ยืนยัน |
| A2c | hw/docs/ | เทียบเงื่อนไข A2c ใน RUBRIC กับหลักฐาน | ยังไม่ยืนยัน |
| A3a | hw/docs/ | เทียบเงื่อนไข A3a ใน RUBRIC กับหลักฐาน | ยังไม่ยืนยัน |
| A3b | hw/docs/ | เทียบเงื่อนไข A3b ใน RUBRIC กับหลักฐาน | ยังไม่ยืนยัน |
| A3c | hw/docs/ | เทียบเงื่อนไข A3c ใน RUBRIC กับหลักฐาน | ยังไม่ยืนยัน |
| A4 | hw/docs/ | เทียบเงื่อนไข A4 ใน RUBRIC กับหลักฐาน | ยังไม่ยืนยัน |
| B1 | hw/plan/ และ hw/agent-team/ | เทียบเงื่อนไข B1 ใน RUBRIC กับหลักฐาน | มี `hw/plan/blocks.json` |
| B2 | hw/plan/ และ hw/agent-team/ | เทียบเงื่อนไข B2 ใน RUBRIC กับหลักฐาน | มี `hw/plan/PLAN.md` · `dag.png` · `gantt-plan.png` |
| B3a | hw/plan/ และ hw/agent-team/ | เทียบเงื่อนไข B3a ใน RUBRIC กับหลักฐาน | มี `hw/plan/REPORT.md` · `gantt-actual.png` |
| B3b | hw/plan/ และ hw/agent-team/ | เทียบเงื่อนไข B3b ใน RUBRIC กับหลักฐาน | มี hw/agent-team/ (board · ledger · state) และ hw/plan/blocks.json |
| C1a | hw/results/ และ hw/evidence/gif/ | เทียบเงื่อนไข C1a ใน RUBRIC กับหลักฐาน | มี `results/deploy/E2E.md` (10 ภาพ) · `nginx_access.log` |
| C1b | hw/results/ และ hw/evidence/gif/ | เทียบเงื่อนไข C1b ใน RUBRIC กับหลักฐาน | มี `evidence/gif/gpu-e2e.gif` |
| C2a | hw/results/ และ hw/evidence/gif/ | เทียบเงื่อนไข C2a ใน RUBRIC กับหลักฐาน | มี predictions ครบทั้ง baseline และ trained · selfcheck K7 PASS · K9 ตรวจครบเฉพาะส่วนที่รันเองได้ |
| C2b | hw/results/ และ hw/evidence/gif/ | เทียบเงื่อนไข C2b ใน RUBRIC กับหลักฐาน | validation status_agreement trained 68.6 vs baseline 49.6 (+19.0) · ผลบนชุดลับตัดสินโดยผู้สอน |
| C2c | hw/results/ และ hw/evidence/gif/ | เทียบเงื่อนไข C2c ใน RUBRIC กับหลักฐาน | trained 68.6 ต่ำกว่าเป้า 75 บน validation (เสี่ยงไม่ได้คะแนนข้อนี้) |
| C3a | hw/results/ และ hw/evidence/gif/ | เทียบเงื่อนไข C3a ใน RUBRIC กับหลักฐาน | มี `loadgen_raw.jsonl.gz` · `summary.json` · selfcheck K10 PASS |
| C3b | hw/results/ และ hw/evidence/gif/ | เทียบเงื่อนไข C3b ใน RUBRIC กับหลักฐาน | ความจุ c1/c2/c3 = 16/16/64 (ดู `SERVING.md`) |
| C3c | hw/results/ และ hw/evidence/gif/ | เทียบเงื่อนไข C3c ใน RUBRIC กับหลักฐาน | error 0.0% ทุกระดับ · มี `gpu-load.gif` |
| C4a | hw/results/ และ hw/evidence/gif/ | เทียบเงื่อนไข C4a ใน RUBRIC กับหลักฐาน | มี `failover_timeline.json` |
| C4b | hw/results/ และ hw/evidence/gif/ | เทียบเงื่อนไข C4b ใน RUBRIC กับหลักฐาน | Failover N=32 errors_40_90 = 0 |
| C4c | hw/results/ และ hw/evidence/gif/ | เทียบเงื่อนไข C4c ใน RUBRIC กับหลักฐาน | มี `gpu-failover.gif` (ถ่ายหลังเหตุการณ์ ระบุไว้แล้ว) |
| C5 | hw/results/ และ hw/evidence/gif/ | เทียบเงื่อนไข C5 ใน RUBRIC กับหลักฐาน | มี `results/serving/SERVING.md` |
| D1 | hw/test/ และ hw/evidence/gif/ | เทียบเงื่อนไข D1 ใน RUBRIC กับหลักฐาน | ตรวจรายละเอียดในรายงาน; ยังไม่ครบ |
| D2a | hw/test/ และ hw/evidence/gif/ | เทียบเงื่อนไข D2a ใน RUBRIC กับหลักฐาน | มีในแผน; ตรวจด้วยตา |
| D2b | hw/test/ และ hw/evidence/gif/ | เทียบเงื่อนไข D2b ใน RUBRIC กับหลักฐาน | มีในแผน; ตรวจด้วยตา |
| D2c | hw/test/ และ hw/evidence/gif/ | เทียบเงื่อนไข D2c ใน RUBRIC กับหลักฐาน | มีในแผน; ตรวจด้วยตา |
| D2d | hw/test/ และ hw/evidence/gif/ | เทียบเงื่อนไข D2d ใน RUBRIC กับหลักฐาน | มีในแผน; ตรวจด้วยตา |
| D3 | hw/test/ และ hw/evidence/gif/ | เทียบเงื่อนไข D3 ใน RUBRIC กับหลักฐาน | มีบันทึกตรวจไขว้ตาม ledger |
| D4a | hw/test/ และ hw/evidence/gif/ | ตารางผลรายข้อใน TEST-REPORT ครบ 119 TC + สคริปต์ตรวจ GIF (960 px, 100 ms, ≤3 MB) | ครบ: 119/119 มีผล (ผ่าน 117 ไม่ผ่าน 2) · GIF 119/119 ผ่านเพดาน |
| D4b | hw/test/ และ hw/evidence/gif/ | เทียบเงื่อนไข D4b ใน RUBRIC กับหลักฐาน | ข้อไม่ผ่าน 2 ข้อจัดสาเหตุแล้ว (TC-SEC-2 แผนผิด · TC-BUG-1 การรันไม่ครบ); ตรวจด้วยตา |
| D5a | hw/test/ และ hw/evidence/gif/ | เทียบเงื่อนไข D5a ใน RUBRIC กับหลักฐาน | ตรวจรายละเอียดในรายงาน; ยังไม่ครบ |
| D5b | hw/test/ และ hw/evidence/gif/ | เทียบเงื่อนไข D5b ใน RUBRIC กับหลักฐาน | ตรวจรายละเอียดในรายงาน; ยังไม่ครบ |
| E1a | hw/DELIVERY.md และ hw/results/ | เทียบเงื่อนไข E1a ใน RUBRIC กับหลักฐาน | มี `results/cost.md` = $1.527 ตรงแถวใน `vast_billing.csv` |
| E1b | hw/DELIVERY.md และ hw/results/ | เทียบเงื่อนไข E1b ใน RUBRIC กับหลักฐาน | instance 67256013 ลบแล้ว · `instances_empty.txt` (รออยู่ใน evidence-live) |
| E1c | hw/DELIVERY.md และ hw/results/ | เทียบเงื่อนไข E1c ใน RUBRIC กับหลักฐาน | มี `vast_backcheck.mp4` (รอ push เข้า evidence-live) |
| E2a | hw/DELIVERY.md และ hw/results/ | เทียบเงื่อนไข E2a ใน RUBRIC กับหลักฐาน | `heartbeat.jsonl` 707 บรรทัด · โซ่ต่อเนื่อง |
| E2b | hw/DELIVERY.md และ hw/results/ | เทียบเงื่อนไข E2b ใน RUBRIC กับหลักฐาน | push ทุก ~10 นาทีระหว่าง heartbeat แรกถึงสุดท้าย |
| E2c | hw/DELIVERY.md และ hw/results/ | เทียบเงื่อนไข E2c ใน RUBRIC กับหลักฐาน | timelapse 269 เฟรมอยู่ในโซ่ heartbeat · `train.mp4` `eval.mp4` |
| E3a | hw/DELIVERY.md | ตาราง US→REQ→TC→ผล ครบทุก Must | มีครบ; US-22 อัปเดตรอบ 7 (SYS-1/BLD-1 ผ่าน) · US-20 ยังไม่ครบเพราะ TC-BUG-1 |
| E3b | hw/DELIVERY.md · TEST-REPORT · summary.json | ข้อสรุปเทียบ Exit Criteria | สอดคล้อง: "ยังส่งมอบไม่ได้" เพราะ EX-2/EX-8 ไม่ผ่าน; EX-1/3/4/5/6/7 ผ่าน · ยังไม่มี summary.json จริง (GPU ไม่ได้รัน) |

รอบ 3: D4a ยังไม่ครบ (GIF 70/119; ผลผ่าน 69, ไม่ผ่าน 2, ยังไม่รัน 48); D5a/D5b การตรวจ G6 เพิ่มเกิดหลังเปิดรายละเอียด และรอบ B ยังไม่ครบ. E3a/E3b clean clone offline build timeout ดู `hw/test/evidence/sys/round3-compose.log`.


รอบ 4: D4a ยังไม่ครบ: ผ่าน 104, ไม่ผ่าน 2, ไม่ได้รัน 13 และ GIF 105/119; 35 เคสใหม่ผ่านและมี GIF. D5a/D5b ตรวจ G6 หลังเปิดรายละเอียดด้วย BUG_MODE=1 และกลับโหมดปกติ แต่ยังไม่ครบตามเกณฑ์ blind และรอบ B; ดู `hw/test/BUG-HUNT.md`. E3a/E3b ยังไม่ผ่าน: clean clone offline build ยังไม่ยืนยันและไม่มีผล GPU จริง.


รอบ 5: D4a มี GIF 118/119 ขาด TC-SYS-1; ผลผ่าน 114 ไม่ผ่าน 4 รอ 1. D4b จัดสาเหตุไว้ใน TEST-REPORT; D5a/D5b พบต่าง 3/3 เมื่อรวมผลหลังเปิดเอกสาร แต่ blind เดิม 2/3 และรอบ B ไม่ครบ. E3a/E3b: clean clone และ GPU จริงยังไม่ยืนยัน.

รอบ 6: D4a ผลรวม 115 ผ่าน 3 ไม่ผ่าน 1 รอ (119 TC); GIF 118/119 ขาด TC-SYS-1. TC-FLT-1 ผ่านหลังแก้สคริปต์ ไม่เปลี่ยนผลคาด; TC-BLD-1 รอ commit จริงและ TC-SEC-2 มี false positives ตาม literal grep. D4b ดูรายละเอียดและหลักฐานใน TEST-REPORT; D5a/D5b และ E3a/E3b คงข้อจำกัดเดิม. ไม่พบเคสที่เคยผ่านแล้วถอยหลังในชุด 117 เคส.

รอบ 7: clean clone จาก commit `ad37e0e` health 200 ใน 47.7 วินาที (TC-SYS-1 ผ่าน; `--no-cache` 105 วินาที) และ TC-BLD-1 ผ่าน (commit จริงทุกหน้า). D4a ครบ 119/119 ผล + GIF; regression บน clone ไม่มีเคสถอยหลัง (`hw/test/evidence/round7/`). E3b ข้อสรุปยัง "ยังส่งมอบไม่ได้" ตาม EX-2/EX-8 (TC-BUG-1) และไม่มีผล GPU จริง; D5a/D5b คงข้อจำกัด blind เดิม.
