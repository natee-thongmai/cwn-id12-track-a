# PLAN · id12-roadcount-a

**โจทย์:** RoadCount ข้อ 1 (แทร็ก A) เลขผู้สอบ 12: เว็บ Next.js+PostgreSQL+docker compose (พอร์ต 3430) + สคริปต์เทรน/ประเมิน/serve/loadgen ของ YOLO11s + เอกสาร + ชุดทดสอบ ตามโครง repo ใน /workspace/final-hw/brief-a/FORMATS-AND-REPO.md ก่อนเริ่มทุกบล็อกให้อ่าน /workspace/final-hw/brief-a/TEAM-RULES.md, /workspace/final-hw/HANDOFF.md และไฟล์ brief-a ที่เกี่ยวกับบล็อกตัวเอง (PROBLEM.md, RUBRIC.md, WEB-SPEC.md, EVIDENCE-AND-SERVING.md, FORMATS-AND-REPO.md, TRAINING-RECIPE.md) path ผลทั้งหมดอยู่ใต้รากของ repo (= cwd) เช่น hw/docs/... ห้ามเห็นหรือใช้ชุดวัดผลลับ ห้ามแสดงความลับ ห้าม push ห้ามใช้ GPU

วางแผนเมื่อ 21/12/2026 11:22 · MAX_AGENTS 6 · บัญชี cyolo1, yolo1, yolo2 · ตัวปรับเวลา k {"yolo": 0.2106, "review": 0.4331, "*": 0.2466}

> แผนนี้ยังไม่ได้รันจริง — KC-QUEST เลือกบัญชีจากโควตา แล้วจำลองเวลาตาม dependency

## 1) โควตาของแต่ละบัญชี

| บัญชี | แพลน | ใช้ไป 5 ชม. | ใช้ไปสัปดาห์ | headroom | รีเซ็ต/หมดอายุ (ชม.) | U | slot | ที่มา |
|---|---|---|---|---|---|---|---|---|
| cyolo1 | plus | 4% | 39% | **61%** | 140.2 | 0.146 | 3 | team.py quota |
| yolo1 | default | 90% | 0% | **10%** | 168.0 | 0.125 | 1 | สมมติ (--accounts) |
| yolo2 | default | 0% | 0% | **100%** | 64.6 | 0.271 | 3 | team.py quota |


## 2) DAG + สกิล + บัญชี

![DAG](dag.png)

**สายวิกฤต:** B01 → B04 → B05 → B06 → B14 · ยาว 13.5M tok

## 3) ตารางแจกงาน (เหตุผล KC-QUEST ทุกบล็อก)

| บล็อก | สกิล | ชื่อ | ขนาด · c | รอ | rank | บัญชี (บทบาท) | เริ่ม–จบ (นาที) | เหตุผล KC-QUEST |
|---|---|---|---|---|---|---|---|---|
| **B01** | 🧠 yolo | โครง hw/ + สัญญากลาง CONTRACT.md | M · 1.5 | – | 13.5 | yolo2 (ทำ) | 0.0–2.6 | ทำ: yolo2 40.4 (U=0.271 F=0.005 S=0.961 S=1.0 L=0.0) · 1.50M ≈ 5ชม. 3.9% / สัปดาห์ 0.49% · อันดับ 2 yolo1 21.0 |
| B03 | 🖼️ image | ภาพประกอบเว็บ: โลโก้ + ภาพสถานะว่าง | S · 0.6 | – | 6.6 | cyolo1 (ทำ) | 0.0–1.8 | ทำ: cyolo1 25.2 (U=0.146 F=0.003 S=0.944 S=0.342 L=0.0) · 0.60M ≈ 5ชม. 1.56% / สัปดาห์ 0.2% |
| **B04** | ⚙️ cyolo | กติกา R1-R4/G1-G12 + DB schema + Outbox + Dispatcher | L · 3 | B01 | 12 | cyolo1 (ทำ) | 2.6–11.9 | ทำ: cyolo1 28.5 (U=0.146 F=0.016 S=0.866 S=0.622 L=0.0) · 3.00M ≈ 5ชม. 7.8% / สัปดาห์ 0.98% |
| B08 | 🧠 yolo | สคริปต์เตรียมข้อมูล + เทรน YOLO11s ตาม TRAINING-RECIPE | L · 3 | B01 | 9 | yolo2 (ทำ) | 2.6–7.9 | ทำ: yolo2 34.3 (U=0.271 F=0.01 S=0.883 S=0.667 L=0.0) · 3.00M ≈ 5ชม. 7.8% / สัปดาห์ 0.98% |
| B10 | ⚙️ cyolo | serve บนเครื่องเช่า: FastAPI micro-batch + NGINX GPU + setup | L · 3 | B01 | 9 | cyolo1 (ทำ) | 2.6–11.9 | ทำ: cyolo1 21.7 (U=0.146 F=0.016 S=0.788 S=0.467 L=0.333) · 3.00M ≈ 5ชม. 7.8% / สัปดาห์ 0.98% |
| B02 | 🧠 yolo | เอกสารกลุ่ม A: User Stories · Requirements · Design · Test data | L · 3 | B01 | 7.5 | yolo2 (ทำ) | 2.6–7.9 | ทำ: yolo2 28.1 (U=0.271 F=0.01 S=0.805 S=0.556 L=0.333) · 3.00M ≈ 5ชม. 7.8% / สัปดาห์ 0.98% |
| B12 | ⚙️ cyolo | เครื่องมือหลักฐาน: dashboard · capture · blur · xfer · ffmpeg · gif · backcheck | L · 3 | B01 | 6 | cyolo1 (ทำ) | 2.6–11.9 | ทำ: cyolo1 14.8 (U=0.146 F=0.017 S=0.71 S=0.311 L=0.667) · 3.00M ≈ 5ชม. 7.8% / สัปดาห์ 0.98% |
| **B05** | ⚙️ cyolo | เว็บ API: auth · สิทธิ์ · ส่งชุด · ผล · แก้ผล · รายงาน · telemetry · test API · health | L · 3 | B04 | 9 | cyolo1 (ทำ) | 11.9–21.1 | ทำ: cyolo1 22.7 (U=0.146 F=0.017 S=0.632 S=0.467 L=0.0) · 3.00M ≈ 5ชม. 7.8% / สัปดาห์ 0.98% |
| B09 | 🧠 yolo | สคริปต์ประเมิน: validation + ชุดลับผ่าน NGINX + COMPARE | L · 3 | B08, B04 | 6 | yolo2 (ทำ) | 11.9–17.1 | ทำ: yolo2 28.6 (U=0.271 F=0.01 S=0.727 S=0.444 L=0.0) · 3.00M ≈ 5ชม. 7.8% / สัปดาห์ 0.98% |
| B11 | ⚙️ cyolo | loadgen c1/c2/c3 + failover + summary + selfcheck | L · 3 | B10 | 6 | cyolo1 (ทำ) | 11.9–21.1 | ทำ: cyolo1 15.8 (U=0.146 F=0.017 S=0.554 S=0.311 L=0.333) · 3.00M ≈ 5ชม. 7.8% / สัปดาห์ 0.98% |
| B13 | 🔍 review | Test Plan ≥30 เคส + Charters + Exploration (ตรวจไขว้ต่างค่าย) | M · 1.5 | B02 | 4.5 | yolo2 (ทำ), cyolo1 (ตรวจ) | 11.9–19.7 | ทำ: yolo2 22.9 (U=0.271 F=0.005 S=0.688 S=0.333 L=0.333) · 1.50M ≈ 5ชม. 3.9% / สัปดาห์ 0.49% · อันดับ 2 yolo1 11.0 <br> ตรวจ: cyolo1 10.9 (U=0.146 F=0.003 S=0.543 S=0.233 L=0.667) · 0.45M ≈ 5ชม. 1.17% / สัปดาห์ 0.15% |
| **B06** | 🧠 yolo | UI Next.js ทุกหน้า + data-testid + build-stamp | L · 3 | B05, B03 | 6 | yolo2 (ทำ) | 21.1–26.4 | ทำ: yolo2 26.9 (U=0.271 F=0.01 S=0.61 S=0.444 L=0.0) · 3.00M ≈ 5ชม. 7.8% / สัปดาห์ 0.98% |
| B07 | ⚙️ cyolo | docker compose + NGINX (จำลอง) + mock-ai + BUG_MODE | M · 1.5 | B05 | 4.5 | cyolo1 (ทำ) | 21.1–25.8 | ทำ: cyolo1 17.1 (U=0.146 F=0.009 S=0.504 S=0.233 L=0.0) · 1.50M ≈ 5ชม. 3.9% / สัปดาห์ 0.49% |
| **B14** | 🧠 yolo | รวม: e2e Playwright ทุก TC + GIF + BUG-HUNT + PLAN-REVIEW + เอกสารส่งมอบ | L · 3 | B06, B07, B09, B11, B12, B13 | 3 | yolo2 (ทำ) | 26.4–31.7 | ทำ: yolo2 22.4 (U=0.271 F=0.01 S=0.532 S=0.222 L=0.0) · 3.00M ≈ 5ชม. 7.8% / สัปดาห์ 0.98% |

## 4) Gantt แผน

![Gantt](gantt-plan.png)

## 5) รอบแจกงาน

| นาทีที่ | บล็อกที่เริ่ม |
|---|---|
| 0 | B03→cyolo1, B01→yolo2 |
| 2.6 | B04→cyolo1, B08→yolo2, B10→cyolo1, B02→yolo2, B12→cyolo1 |
| 11.9 | B05→cyolo1, B09→yolo2, B11→cyolo1, B13→yolo2+cyolo1 |
| 21.1 | B06→yolo2, B07→cyolo1 |
| 26.4 | B14→yolo2 |

## 6) สรุป

- บล็อก 14 · แจกได้ 14 · agent พร้อมกันสูงสุด 5/6
- เวลาประมาณ 31.7 นาที (แท่ง Gantt) · ไฟล์ผลของทีม: `/workspace/plans/id12-roadcount-a/app/`

ต่อไป: `dagplan.py export id12-roadcount-a` → `dagplan.py run id12-roadcount-a` → `dagplan.py report id12-roadcount-a`
