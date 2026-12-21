# CONTRACT · RoadCount (id12 · Track A)

สัญญากลางที่ทุกบล็อก (B02–B14) ต้องอ่านก่อนเขียนโค้ดหรือเอกสาร · เจ้าของ: **B01** · ฉบับ 1 (2026-12-21)

## 0. วิธีใช้สัญญานี้

- **ลำดับความสำคัญ:** ไฟล์ใน `/workspace/final-hw/brief-a/` (PROBLEM · WEB-SPEC · EVIDENCE-AND-SERVING · FORMATS-AND-REPO · RUBRIC · TRAINING-RECIPE) > สัญญานี้ > ทางเลือกของแต่ละบล็อก · ถ้าสัญญานี้ขัดกับ brief ให้ทำตาม brief แล้วรายงานด้วยบรรทัด `BOARD: CONTRACT-ISSUE <หัวข้อ> <รายละเอียด>`
- **ห้ามแก้ไฟล์นี้** ยกเว้น B01 หรือผู้ควบคุม · บล็อกอื่นที่ต้องการเปลี่ยนสัญญาให้รายงาน `BOARD: CONTRACT-ISSUE ...` แล้วทำตามสัญญาเดิมไปก่อน
- path ทั้งหมดนับจากรากของ repo (`/workspace/final-hw/track-a` = `/workspace/plans/id12-roadcount-a/app`)
- ค่าที่เป็นตัวพิมพ์ `โค้ด` คือค่าตายตัว ให้ใช้ตรงตัวอักษร (ตัวพิมพ์เล็ก/ใหญ่ต้องตรง)
- ป้ายเครื่องของข้อนี้: `hw-12a-<nonce6>` · ใน repo ใช้ `hw-12a-xxxxxx` แทนจนถึงวัน T0 · **ห้ามเขียนค่า nonce เต็ม, API key, token หรือรหัสผ่านจริงลงไฟล์ใด** (ใช้ `<AI_API_KEY>`)

### 0.1 การตัดสินใจที่สัญญานี้กำหนด (brief ไม่ได้ระบุ)

| รหัส | การตัดสินใจ | เหตุผล |
|---|---|---|
| D1 | endpoint ของโมเดล = `POST /predict` · multipart field ชื่อ `file` (1 ภาพต่อคำขอ) · ตอบ `{"tag", "model", "raw": {"boxes", "conf_threshold", "imgsz"}}` | 1 คำขอต่อ 1 รายการตาม brief · ใช้ร่วมกันทั้ง mock · serve · eval · loadgen |
| D2 | `mock-ai-0` และ `mock-ai-1` ใช้ network namespace ของ `nginx` (`network_mode: "service:nginx"`) แล้วฟังที่ `8101` และ `8201` → upstream ของโหมดจำลองคือ `127.0.0.1:8101` และ `127.0.0.1:8201` | `X-Upstream` / `$upstream_addr` รูปแบบเดียวกับโหมด GPU (81xx = กลุ่ม GPU 0 · 82xx = กลุ่ม GPU 1) · `docker compose stop mock-ai-1` ทำให้พอร์ต 8201 ปฏิเสธการเชื่อมต่อทันที → NGINX failover |
| D3 | Dispatcher ส่ง header `X-Attempt: <1-3>` · mock ใช้ค่านี้ตัดสิน `fail2` (ไม่ใช้ตัวนับภายใน process) | ครั้งที่ 1–3 อาจไปคนละ mock · ตัวนับภายในของแต่ละ mock จะนับผิด |
| D4 | R4 ใช้ขนาดภาพที่ **web อ่านจาก header ของไฟล์เอง** ตอนรับชุด (เก็บ `width` `height`) · ทุกรายการยังถูกส่งไปโมเดลตามปกติ · อ่านขนาดไม่ได้ → `INVALID` | brief: "ตรวจจากภาพจริงเสมอ แม้ในโหมดจำลอง" · ทุกรายการใช้เส้นทางเดียว (`decideStatus`) |
| D5 | ชนิดไฟล์ของ G2 = นามสกุล `.jpg` `.jpeg` `.png` (ไม่สนตัวพิมพ์) **และ** magic bytes เป็น JPEG (`ffd8ff`) หรือ PNG (`89504e470d0a1a0a`) | "มีไฟล์ผิดชนิด" ตัดสินจากเนื้อไฟล์จริง · ไฟล์ 0 ไบต์ = ผิดชนิด |
| D6 | ลำดับการตรวจชุด: G12 (สิทธิ์) → G1 → G3 → G2 → G6 · ปฏิเสธที่ข้อแรกที่ผิด ไม่บันทึกรายการใด | ข้อความ error คาดเดาได้ |
| D7 | G5 ลองซ้ำ **ใน worker เดิม** (ไม่คืนเข้าคิว) รอ `RETRY_BACKOFF_MS` ระหว่างครั้ง · `data-seq` ได้ครั้งเดียวตอนหยิบครั้งแรก | G4 วัดจาก `data-seq` ของการหยิบครั้งแรก · การลองซ้ำไม่ทำให้ลำดับเพี้ยน |
| D8 | `original_status` = สถานะที่กติกาตัดสิน (ตั้งครั้งเดียวตอนได้สถานะสุดท้าย ไม่เปลี่ยนเมื่อแก้ผล) · `status` = สถานะปัจจุบันหลังแก้ผล · ประวัติทุกครั้งอยู่ในตาราง `overrides` | "เก็บสถานะเดิม ผู้แก้ และเวลา" (G8) |
| D9 | แก้ผลได้เฉพาะรายการที่มีสถานะสุดท้ายแล้ว · สถานะใหม่ ∈ `OK` `WARN` `ALERT` `INVALID` | `QUEUED`/`PROCESSING` ยังไม่มีผลให้แก้ |
| D10 | ไม่ได้ล็อกอิน → 302 ไป `/login` · ล็อกอินแล้วแต่บทบาทไม่มีสิทธิ์ → HTTP 403 · หน้า `/login` **ไม่** พาผู้ที่ล็อกอินแล้วไปหน้าอื่นเอง | WEB-SPEC: "ถูกพากลับ /login หรือได้รหัส 403" · กันชุดทดสอบเห็น URL ผิด |
| D11 | `/api/test/reset` ใช้ `TRUNCATE` **ไม่** `RESTART IDENTITY` · Dispatcher เขียนผลด้วย `WHERE id=$1 AND status='PROCESSING'` | กันผลของคำขอที่ค้างก่อน reset ไปทับรายการใหม่ที่ได้ id ซ้ำ |
| D12 | โค้ดฝั่งเซิร์ฟเวอร์เรียกกติกาผ่าน `hw/app/web/lib/active-rules.mjs` เท่านั้น (`BUG_MODE=1` สลับเป็นชุดที่มีบั๊ก) · ห้าม import `rules.mjs` ตรงนอกจากในชุดทดสอบ | BUG_MODE เปลี่ยนที่จุดเดียว |
| D13 | บรรทัด error ใน `*predictions.jsonl` ใช้ `"raw": {}` · `"answer": null` · `"error": "<สาเหตุ>"` | schema กำหนด `raw` เป็น object · `{}` ไม่ทำให้นับซ้ำได้ค่าผิด |
| D14 | หน้า `report` แสดง `report-row` ครบ 2 แถว (`U1` `U2`) เสมอ แม้ไม่มีรายการ (`data-ok-rate="NA"` · `data-alert="none"`) | "1 แถวต่อ 1 หน่วยงาน" |
| D15 | web = Next.js (pages router) ที่ถูกโหลดใน custom server `hw/app/web/server.mjs` ซึ่งรับ `/api/*` เอง ตรวจสิทธิ์หน้า และรัน Dispatcher ใน process เดียวกัน | แยกเจ้าของไฟล์ API (B05) กับหน้า UI (B06) ได้ชัด |

---

## 1. Service และพอร์ต

### 1.1 docker compose (โหมดจำลอง · เครื่องเรา · `hw/app/docker-compose.yml`)

| service | build / image | พอร์ตใน container | เปิดออก host | หน้าที่ |
|---|---|---|---|---|
| `web` | build `./web` (Node 22 bookworm-slim) | `3430` | `3430:3430` | Next.js UI + `/api/*` + Dispatcher (in-process) |
| `db` | `postgres:16-alpine` | `5432` | ไม่เปิด | PostgreSQL · บัญชี รายการ ผล ประวัติแก้ผล · Outbox · volume `pgdata` |
| `nginx` | build `./nginx` หรือ `nginx:1.27-alpine` + template | `8080` | ไม่เปิด | `least_conn` + Passive Failover · ตรวจ Bearer · `log_format hw` · ล็อกที่ `hw/app/logs/` |
| `mock-ai-0` | build `./mock-ai` · `network_mode: "service:nginx"` | `8101` (ใน netns ของ nginx) | ไม่เปิด | upstream กลุ่ม GPU 0 จำลอง |
| `mock-ai-1` | build `./mock-ai` · `network_mode: "service:nginx"` | `8201` (ใน netns ของ nginx) | ไม่เปิด | upstream กลุ่ม GPU 1 จำลอง |

- ชื่อ service ต้องเป็น 5 ชื่อนี้เท่านั้น (WEB-SPEC §1)
- `web` `depends_on`: `db` (condition `service_healthy` · healthcheck `pg_isready`) · `nginx` (started) · `mock-ai-*` `depends_on: nginx`
- `web` ตั้ง `extra_hosts: ["host.docker.internal:host-gateway"]` เพื่อใช้ SSH tunnel ในโหมด GPU
- `nginx` mount `./logs:/var/log/hw` → ได้ `hw/app/logs/nginx_access.log` และ `hw/app/logs/nginx_error.log` บน host
- `web` mount `../../.git:/repo-git:ro` (อ่านรหัส commit แบบสั้นจาก `HEAD`) · ถ้าอ่านไม่ได้ใช้ env `GIT_COMMIT` · ถ้าไม่มีอีกแสดง `unknown`
- เปิดระบบ: `cd hw/app && cp .env.example .env && docker compose up -d --build` → `GET http://127.0.0.1:3430/api/health` = 200 `{"status":"ok"}` ภายใน 600 วินาที

### 1.2 เครื่องที่เช่า (โหมด GPU · 1 โหนด × 2 GPU)

| ส่วน | ที่อยู่ | หมายเหตุ |
|---|---|---|
| NGINX | `0.0.0.0:8080` (พอร์ตเดียวที่เปิดออก) | `least_conn` · `proxy_next_upstream error timeout non_idempotent` · `max_fails=1 fail_timeout=10s` (ค่าเริ่ม ปรับได้ รายงานใน `SERVING.md`) |
| กลุ่ม GPU 0 | `127.0.0.1:8101`–`8104` · `CUDA_VISIBLE_DEVICES=0` | ใช้ 1–4 พอร์ต จำนวนเท่ากับกลุ่ม GPU 1 |
| กลุ่ม GPU 1 | `127.0.0.1:8201`–`8204` · `CUDA_VISIBLE_DEVICES=1` | Failover หยุดทุก process ของกลุ่มนี้ |
| ล็อก NGINX | `/root/hw/results/serving/nginx_access.log` · `/root/hw/results/serving/nginx_error.log` | เขียนตรงขณะรัน ห้ามหมุน/ตัดไฟล์ |
| eval · loadgen | ยิงที่ `http://127.0.0.1:8080` เท่านั้น | ห้ามเรียก upstream ตรง |

| แบบ | upstream ใน NGINX | process | ไฟล์ conf ที่ commit |
|---|---|---|---|
| `c1` | `127.0.0.1:8101` | 1 process GPU 0 · `MAX_BATCH=1` | `hw/results/serving/nginx_c1.conf` |
| `c2` | `127.0.0.1:8101` | 1 process GPU 0 · micro-batching (`MAX_BATCH=32` · `BATCH_WAIT_MS=5`) | `hw/results/serving/nginx_c2.conf` |
| `c3` · eval · failover | `127.0.0.1:8101..810k` + `127.0.0.1:8201..820k` (k = 1–4 เท่ากัน) | k process ต่อ GPU | `hw/results/serving/nginx.conf` |

- เว็บบนเครื่องเราเรียกเครื่องที่เช่าผ่าน SSH tunnel: `ssh -N -L 18080:127.0.0.1:8080 root@<vast-host> -p <port>` แล้วตั้ง `AI_BASE_URL=http://host.docker.internal:18080` (หรือ URL สาธารณะของพอร์ต 8080 ที่ Vast.ai map ให้)

---

## 2. Environment และ `.env.example`

ไฟล์ `hw/app/.env.example` (เจ้าของ B01) คือค่าโหมดจำลองที่ใช้ได้ทันที · `.env` จริงไม่ commit (`.gitignore` มีแล้ว) · compose ควรส่งค่าแบบ `environment: KEY: ${KEY:-<ค่าเริ่ม>}` เพื่อให้ทั้ง `.env` และ shell env (เช่น `BUG_MODE=1 docker compose up -d`) ใช้ได้

### 2.1 ตัวแปรของเครื่องเรา (`hw/app/.env`)

| ตัวแปร | ค่าใน `.env.example` | ผู้ใช้ | ความหมาย |
|---|---|---|---|
| `AI_MODE` | `mock` | web | `mock` หรือ `gpu` · แสดงใน `build-stamp` |
| `ENABLE_TEST_API` | `1` | web | `1` เปิด `/api/test/*` · ค่าอื่น → `/api/test/*` ตอบ 404 |
| `TEST_KEY` | `hw-test-key` | web | ค่าที่ต้องตรงกับ header `X-Test-Key` |
| `BUG_MODE` | `0` | web | `1` → `active-rules.mjs` ใช้กติกาที่มีบั๊ก 3 ข้อ (§8.5) |
| `MOCK_DELAY_MS` | `200` | mock-ai-0/1 | หน่วงต่อคำขอ (มิลลิวินาที) |
| `STUDENT_TAG` | `hw-12a-xxxxxx` | web · nginx · mock | ป้ายเครื่อง · วัน T0 เจ้าของงานแก้เป็น `hw-12a-<nonce6>` ทั้งใน `.env.example` และ `.env` |
| `SEED_PASSWORD` | `Hw-test-pass` | web | รหัสผ่านของ 4 บัญชีที่ seed ตอนเริ่ม (โหมด GPU ให้ตั้งค่าของตัวเองใน `.env`) |
| `SESSION_SECRET` | `mock-only-session-secret-not-for-gpu-mode` | web | กุญแจ HMAC ของ cookie session (ค่าจำลอง ไม่ใช่ความลับจริง) |
| `GIT_COMMIT` | ว่าง | web | สำรองเมื่ออ่าน `/repo-git` ไม่ได้ |
| `VAST_INSTANCE_ID` | ว่าง | web | โหมด GPU แสดงใน `build-stamp` |
| `POSTGRES_USER` · `POSTGRES_PASSWORD` · `POSTGRES_DB` | `roadcount` · `roadcount-local-only` · `roadcount` | db | ค่าของ container ในเครื่อง (ไม่ใช่ความลับจริง) |
| `DATABASE_URL` | `postgres://roadcount:roadcount-local-only@db:5432/roadcount` | web | |
| `AI_BASE_URL` | `http://nginx:8080` | web (Dispatcher) | โหมด GPU: `http://host.docker.internal:18080` |
| `AI_API_KEY` | `mock-only-not-a-secret` | web · nginx · mock | Bearer key · โหมด GPU ใส่ค่าจริงใน `.env` เท่านั้น |
| `AI_TIMEOUT_MS` | `60000` | web | timeout ต่อครั้ง (G5: เกิน 60 วินาที = ไม่สำเร็จ) |
| `AI_UPSTREAMS` | `127.0.0.1:8101,127.0.0.1:8201` | web (telemetry) | รายการแถว `upstream-row` ที่แสดงเสมอ (โหมด GPU: 8101..810k,8201..820k) |
| `DISPATCH_CONCURRENCY` | `4` | web | จำนวน worker ที่ส่งพร้อมกัน |
| `DISPATCH_POLL_MS` | `100` | web | รอบตรวจคิวเมื่อคิวว่างหรือหยุดอยู่ |
| `RETRY_BACKOFF_MS` | `200` | web | รอก่อนลองซ้ำ (G5) |
| `MOCK_CONF_THRESHOLD` | `0.25` | mock | ค่า `raw.conf_threshold` ที่ mock ตอบ |
| `MOCK_IMGSZ` | `640` | mock | ค่า `raw.imgsz` ที่ mock ตอบ |

ตัวแปรที่ compose ตั้งเองต่อ service (ไม่อยู่ใน `.env`): `MOCK_PORT=8101` / `8201` · `MOCK_NAME=mock-ai-0` / `mock-ai-1` · `PORT=3430` (web) · `TZ=UTC` ทุก container (วันของรายงานคิดเป็น Asia/Bangkok ในโค้ด)

**การเพิ่มตัวแปร:** B05 และ B07 เพิ่ม key ใหม่ต่อท้าย `.env.example` ได้ในหัวข้อ `# --- added by Bxx ---` โดยไม่แก้ key เดิม และต้องแจ้ง `BOARD:` · บล็อกอื่นแจ้ง `BOARD: CONTRACT-ISSUE`

### 2.2 ตัวแปรของเครื่องที่เช่า (ตั้งใน shell หรือ `~/hw/serve.env` ที่ไม่ commit)

| ตัวแปร | ใช้ใน | ความหมาย |
|---|---|---|
| `NONCE` | train · eval · loadgen · dashboard | **อ่านจาก env เท่านั้น ห้ามเขียนลงไฟล์ ห้ามพิมพ์ลงล็อก** · ใช้คำนวณ `SEED` และ `ORDER` |
| `STUDENT_TAG` | ทุกสคริปต์ | ค่า `tag` ของทุกบรรทัดในทุกล็อก · ต้องตรง `^hw-12a-[a-z0-9]{6}$` และเท่ากับ `hw-12a-` + 6 ตัวแรกของ `NONCE` |
| `AI_API_KEY` | serve · nginx · eval · loadgen | Bearer key (NGINX อ่านจากไฟล์ include ที่ไม่ commit) |
| `PORT` | serve | 8101–8104 หรือ 8201–8204 |
| `CUDA_VISIBLE_DEVICES` | serve | `0` สำหรับ 81xx · `1` สำหรับ 82xx |
| `MODEL_KIND` | serve | `baseline` (yolo11s.pt ไม่เทรน) หรือ `trained` |
| `WEIGHTS` | serve | path ของ `.pt` |
| `CONF_THRESHOLD` | serve | ค่าเดียวที่เลือกจาก validation (0.10–0.90) ใช้ทั้ง baseline และ trained |
| `IMGSZ` · `NMS_IOU` | serve | ค่าเดียวกันทั้ง baseline และ trained (บันทึกใน `train-config.json`) |
| `MAX_BATCH` · `BATCH_WAIT_MS` | serve | micro-batching (`c1`: `MAX_BATCH=1`) |
| `HW_RESULTS` | eval · loadgen · failover | ค่าเริ่ม `/root/hw/results` |

- `SEED = int(sha256(NONCE)[:8], 16)` · `ORDER = sorted(IDS, key=sha256(f"{NONCE}:{id}"))` ตาม WEB-SPEC "ค่าที่ได้จาก nonce" · loadgen: ผู้ใช้ `u` คำขอที่ `j` ใช้ `ORDER[(u + j) % len(ORDER)]`
- เวลาในทุกไฟล์ผล: UTC ISO 8601 ละเอียดมิลลิวินาที ลงท้าย `Z` เช่น `2026-12-20T08:15:30.123Z` (JS `new Date().toISOString()` · Python `datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")`)

---

## 3. HTTP contract: เบราว์เซอร์ → web → NGINX → upstream

```text
เบราว์เซอร์ --HTTP :3430--> web (server.mjs: /api/* + Next.js pages)
                              |  INSERT items (QUEUED)            PostgreSQL (Outbox)
                              |  Dispatcher: pick (G4) -> PROCESSING
                              +--POST /predict + Bearer + X-Attempt--> NGINX :8080 --least_conn--> upstream 81xx / 82xx
                              <--200 {raw} + X-Request-Id + X-Upstream--                <-- {tag, model, raw}
                              |  countAnswer(raw) -> decideStatus(answer, width, height) -> UPDATE items
```

### 3.1 Web API (B05 เขียน · B06 และชุดทดสอบเรียก)

ทุก error ตอบ JSON `{"error": "<CODE>", "message": "<ข้อความภาษาไทย>"}` · ทุกคำตอบเป็น `application/json; charset=utf-8` ยกเว้น CSV

| Method · path | สิทธิ์ | Request | สำเร็จ | ผิดพลาด |
|---|---|---|---|---|
| `GET /api/health` | ทุกคน | — | 200 `{"status":"ok"}` (เมื่อ DB พร้อมและ migrate แล้ว) | 503 `{"status":"starting"}` |
| `GET /api/build` | ทุกคน | — | 200 `{"tag","mode","commit","utc","instance"}` | — |
| `POST /api/login` | ทุกคน | JSON `{"username","password"}` | 200 `{"user":{"username","role","unit"},"home":"/submit"}` + `Set-Cookie: rc_session=...` | 401 `BAD_CREDENTIALS` |
| `POST /api/logout` | ทุกคน | — | 200 `{"ok":true}` + ลบ cookie | — |
| `GET /api/me` | ล็อกอิน | — | 200 `{"username","role","unit"}` | 401 `UNAUTHENTICATED` |
| `POST /api/batches` | `staff` | `multipart/form-data`: `files` (ซ้ำได้ 0–n ไฟล์) · `urgent` (`true` `1` `on` = ด่วน · อื่น ๆ/ไม่มี = ปกติ) | 201 `{"batch_id","accepted":n,"items":[{"id","item","status":"QUEUED"}]}` | 400 `G1_EMPTY` `G1_TOO_MANY` `G3_URGENT_LIMIT` `G2_TYPE` `G2_SIZE` · 429 `G6_CAPACITY` + header `Retry-After: <วินาที>` + body `"retry_after"` · 401 · 403 |
| `GET /api/items` | `staff` (หน่วยงานตัวเอง) · `reviewer` (ทุกหน่วย) | — | 200 `{"items":[Item…]}` ใหม่อยู่บน (`id DESC`) **ไม่แบ่งหน้า** | 401 · 403 |
| `POST /api/items/:id/override` | `reviewer` | JSON `{"status","reason"}` | 200 `{"item":Item}` | 400 `G8_REASON_SHORT` `BAD_STATUS` `NOT_FINAL` · 403 `FORBIDDEN` · 404 `NOT_FOUND` |
| `GET /api/report?date=YYYY-MM-DD` | `reviewer` | ไม่ใส่ `date` = วันนี้ตาม Asia/Bangkok | 200 `{"date","threshold":"70.0","rows":[ReportRow U1, ReportRow U2]}` | 400 `BAD_DATE` · 401 · 403 |
| `GET /api/report.csv?date=YYYY-MM-DD` | `reviewer` | เหมือนด้านบน | 200 `text/csv; charset=utf-8` · `Content-Disposition: attachment; filename="report-<date>.csv"` · header G11 + 1 บรรทัดต่อหน่วย (`U1` แล้ว `U2`) · ขึ้นบรรทัดด้วย `\n` | เหมือนด้านบน |
| `GET /api/telemetry` | `admin` | — | 200 `{"pending":P,"dispatcher":{"paused","urgent_streak","last_seq"},"upstreams":[{"upstream","state","count","last_ok_at","last_status"}]}` | 401 · 403 |
| `POST /api/test/reset` | header `X-Test-Key` | — | 200 `{"ok":true}` (ล้างรายการ ผล ประวัติแก้ผล attempts · คงบัญชี · Dispatcher ทำงาน · `last_seq=0` · `urgent_streak=0`) | 404 `TEST_API_DISABLED` · 403 `BAD_TEST_KEY` |
| `POST /api/test/dispatcher` | header `X-Test-Key` | JSON `{"paused":true}` หรือ `{"paused":false}` | 200 `{"paused":<bool>}` | 400 · 404 · 403 |

**Item (JSON)**

```json
{"id": 41, "item": "c12_b1_t3_a.jpg", "unit": "U1", "urgent": false,
 "status": "WARN", "original_status": "WARN", "seq": 7, "attempts": 1,
 "upstream": "127.0.0.1:8201", "request_id": "5b1e0c7a9d2f4e6b8a1c3d5e7f901234",
 "received_at": "2026-12-21T04:10:00.000Z", "finished_at": "2026-12-21T04:10:00.420Z",
 "width": 640, "height": 640, "answer": {"car": 12, "bus": 1, "truck": 3}, "error": null,
 "override": null}
```

- `original_status` เป็น `null` จนกว่าจะได้สถานะสุดท้าย · `seq` `upstream` `request_id` `answer` `finished_at` เป็น `null` เมื่อยังไม่มี
- `override` = `null` หรือ `{"old_status","new_status","reason","by","at"}` ของการแก้ครั้งล่าสุด

**ReportRow (JSON):** `{"unit":"U1","total":10,"ok":7,"warn":2,"alert":1,"invalid":0,"error":0,"ok_rate":"70.0","alert_flag":"none"}` · `total` = OK+WARN+ALERT+INVALID+ERROR ของรายการที่ `received_at` ตรงวันนั้นตาม Asia/Bangkok · ใช้ `status` หลังแก้ผล

**ข้อความไทยที่แนะนำ** (แสดงใน `submit-error` / `override-error` / `login-error`): `G1_EMPTY` "กรุณาเลือกภาพอย่างน้อย 1 ภาพ" · `G1_TOO_MANY` "ส่งได้ไม่เกิน 30 ภาพต่อชุด" · `G2_TYPE` "รับเฉพาะไฟล์ JPG หรือ PNG" · `G2_SIZE` "ไฟล์ต้องมีขนาดไม่เกิน 5 MB" · `G3_URGENT_LIMIT` "ชุดด่วนส่งได้ไม่เกิน 5 ภาพ" · `G6_CAPACITY` "คิวงานปกติเต็ม กรุณาส่งใหม่ในอีก {retry_after} วินาที" · `G8_REASON_SHORT` "เหตุผลต้องยาวอย่างน้อย 10 ตัวอักษร" · `BAD_CREDENTIALS` "ชื่อผู้ใช้หรือรหัสผ่านไม่ถูกต้อง"

**บัญชีและ session**

| ชื่อผู้ใช้ | `role` | `unit` | หน้าแรกหลังล็อกอิน |
|---|---|---|---|
| `staff1` | `staff` | `U1` | `/submit` |
| `staff2` | `staff` | `U2` | `/submit` |
| `reviewer1` | `reviewer` | `null` | `/results` |
| `admin1` | `admin` | `null` | `/telemetry` |

- seed ตอนเริ่ม web แบบ idempotent · รหัสผ่าน = `SEED_PASSWORD` · hash ด้วย `node:crypto` scrypt (รูปแบบ `scrypt$<salt_b64>$<hash_b64>`) ไม่ใช้ native dependency
- cookie `rc_session` = `base64url(JSON payload).base64url(HMAC-SHA256(SESSION_SECRET))` · payload `{"uid","username","role","unit","iat"}` · `HttpOnly` · `SameSite=Lax` · `Path=/` · อายุ 12 ชั่วโมง · `/api/test/reset` ไม่ล้าง session

**การป้องกันหน้า (server.mjs ทำก่อนส่งต่อให้ Next.js)**

| path | บทบาทที่เข้าได้ | ไม่ได้ล็อกอิน | บทบาทไม่มีสิทธิ์ |
|---|---|---|---|
| `/login` | ทุกคน | แสดงฟอร์ม | แสดงฟอร์ม (ไม่ redirect) |
| `/` | — | 302 `/login` | 302 ไปหน้าแรกของบทบาท |
| `/submit` | `staff` | 302 `/login` | 403 |
| `/results` | `staff` · `reviewer` | 302 `/login` | 403 |
| `/report` | `reviewer` | 302 `/login` | 403 |
| `/telemetry` | `admin` | 302 `/login` | 403 |

หน้า 403 เป็น HTML ภาษาไทย ("ไม่มีสิทธิ์เข้าหน้านี้") มี `data-testid="forbidden-message"` และ `build-stamp` · API ตอบ 401 `UNAUTHENTICATED` / 403 `FORBIDDEN`

### 3.2 Dispatcher → NGINX → upstream: `POST /predict`

**คำขอ** (Dispatcher · สคริปต์ eval · loadgen ใช้รูปแบบเดียวกัน)

```http
POST /predict HTTP/1.1
Host: <host ของ AI_BASE_URL>
Authorization: Bearer <AI_API_KEY>
X-Item-Id: 41            (เฉพาะ Dispatcher · ไม่บังคับ)
X-Attempt: 2             (เฉพาะ Dispatcher · 1–3 · mock ใช้ตัดสิน fail2)
Content-Type: multipart/form-data; boundary=----hw

------hw
Content-Disposition: form-data; name="file"; filename="c12_b1_t3_a.jpg"
Content-Type: image/jpeg

<ไบต์ของภาพ>
------hw--
```

- Dispatcher ส่ง `filename` = ชื่อไฟล์เดิมที่ผู้ใช้อัปโหลด (mock อ่านชื่อนี้) · eval/loadgen ส่งชื่อไฟล์ของ `hidden_eval/` ตามเดิม
- 1 คำขอ = 1 ภาพ · timeout ฝั่งผู้เรียก 60 วินาที (`AI_TIMEOUT_MS`)

**คำตอบ 200 จาก upstream (ผ่าน NGINX)**

```json
{"tag": "hw-12a-xxxxxx", "model": "trained",
 "raw": {"boxes": [{"cls": "car", "conf": 0.9134, "xyxy": [12, 40, 118, 96]},
                   {"cls": "truck", "conf": 0.2210, "xyxy": [300, 210, 420, 330]}],
         "conf_threshold": 0.25, "imgsz": 640}}
```

| ช่อง | ข้อกำหนด |
|---|---|
| `raw.boxes[]` | **ทุกกรอบที่ `conf` ≥ 0.10** (ไม่ตัดด้วย `conf_threshold`) · `cls` ∈ `car` `bus` `truck` เท่านั้น · `conf` ปัดทศนิยม 4 ตำแหน่ง · `xyxy` = 4 จำนวนเต็ม พิกเซลของภาพต้นฉบับ |
| `raw.conf_threshold` | ค่าเดียวที่ใช้ตลอด (0.10–0.90) · mock = `MOCK_CONF_THRESHOLD` |
| `raw.imgsz` | จำนวนเต็ม · mock = `MOCK_IMGSZ` |
| `tag` | `STUDENT_TAG` ของ upstream (ไม่บังคับ แต่ serve และ mock ใส่เสมอ) |
| `model` | `baseline` · `trained` · `mock` (ไม่บังคับ) |

- upstream **ไม่ส่ง** `answer` และไม่คิดสถานะ · ผู้เรียกคำนวณ `answer = countAnswer(raw)` (§8) เอง
- Baseline ของ serve: นับ COCO `2`→`car` · `5`→`bus` · `7`→`truck` · คลาสอื่นทิ้ง

**header ที่ NGINX เพิ่มในคำตอบ** (ผู้เรียกบันทึก "ตามที่ได้รับ" ห้ามสร้างเอง · ไม่มี header → `null`)

| header | ค่า | ผู้เรียกเก็บเป็น |
|---|---|---|
| `X-Request-Id` | `$request_id` (32 ตัวฐาน 16) · NGINX ส่งค่าเดียวกันไป upstream ด้วย `proxy_set_header X-Request-Id $request_id` | `request_id` |
| `X-Upstream` | `$upstream_addr` เช่น `127.0.0.1:8201` · เมื่อ NGINX ลองซ้ำ: `127.0.0.1:8201, 127.0.0.1:8101` (ตัวสุดท้ายคือตัวที่ตอบ) | `x_upstream` / `items.upstream` |

**รหัสสถานะ**

| สถานะ | เกิดเมื่อ | Dispatcher (G5) |
|---|---|---|
| 200 + JSON ที่มี `raw.boxes` (array) และ `raw.conf_threshold` (number) | สำเร็จ | สำเร็จ → คิดสถานะ |
| 200 แต่ JSON แปลงไม่ได้ / ไม่มี `raw` | คำตอบเสีย | ไม่สำเร็จ (`error="bad_response"`) |
| 400 `{"error":"no_file"}` | ไม่มี part `file` | ไม่สำเร็จ |
| 401 `{"error":"unauthorized"}` | Bearer ไม่ตรง (NGINX หรือ upstream) | ไม่สำเร็จ |
| 413 | เกิน `client_max_body_size 32m` | ไม่สำเร็จ |
| 500 `{"error":"mock_failure"}` | mock: `poison` · `fail2` ครั้งที่ 1–2 | ไม่สำเร็จ |
| 502 / 504 | NGINX ไม่มี upstream ที่ตอบได้ / หมดเวลา | ไม่สำเร็จ |
| 503 `{"error":"not_ready"}` | upstream ยังโหลดโมเดลไม่เสร็จ | ไม่สำเร็จ |
| `status = 0` (ฝั่งผู้เรียก) | เชื่อมต่อไม่ได้ / เกิน 60 วินาที | ไม่สำเร็จ (`error="timeout"` หรือ `"connect: …"`) |

**`GET /health`** ที่ upstream: 200 `{"status":"ok","model":"trained|baseline|mock","port":8101}` (ไม่ต้องมี Bearer เมื่อเรียกตรงที่ 127.0.0.1) · ผ่าน NGINX ต้องมี Bearer

### 3.3 ข้อกำหนด NGINX (ทั้ง mock `hw/app/nginx/` และ GPU `hw/app/ai/serve/nginx/`)

```nginx
log_format hw '$request_id|$msec|$upstream_addr|$upstream_response_time|$request_time|$status|$request_method|$uri|hw-12a-xxxxxx';
map $http_authorization $hw_auth_ok { default 0; "Bearer <AI_API_KEY>" 1; }   # GPU: อยู่ในไฟล์ include ที่ไม่ commit
upstream hw_ai {
    least_conn;
    server 127.0.0.1:8101 max_fails=1 fail_timeout=10s;
    server 127.0.0.1:8201 max_fails=1 fail_timeout=10s;   # GPU: 8101..810k + 8201..820k
}
server {
    listen 8080;
    client_max_body_size 32m;
    access_log /var/log/hw/nginx_access.log hw;            # GPU: /root/hw/results/serving/nginx_access.log
    error_log  /var/log/hw/nginx_error.log warn;           # GPU: /root/hw/results/serving/nginx_error.log
    add_header X-Request-Id $request_id always;
    add_header X-Upstream   $upstream_addr always;
    location / {
        if ($hw_auth_ok = 0) { return 401 '{"error":"unauthorized"}'; }
        proxy_pass http://hw_ai;
        proxy_http_version 1.1;
        proxy_set_header Connection "";
        proxy_set_header X-Request-Id $request_id;
        proxy_hide_header X-Request-Id;
        proxy_hide_header X-Upstream;
        proxy_next_upstream error timeout non_idempotent;
        proxy_connect_timeout 2s;
        proxy_send_timeout 65s;
        proxy_read_timeout 65s;
    }
}
```

- ช่องสุดท้ายของ `log_format hw` เป็นข้อความตายตัว = ป้ายเครื่อง · โหมดจำลองแทนค่าจาก `STUDENT_TAG` ด้วย template ของ image nginx (envsubst แทนเฉพาะตัวแปรที่มีใน env · `$request_id` ฯลฯ ไม่ถูกแทน)
- ไฟล์ `nginx*.conf` ที่ commit ห้ามมี key จริง: ใช้ `include` ไฟล์ key ที่ไม่ commit หรือแทนเป็น `<AI_API_KEY>`
- upstream ทุกตัวเป็น `127.0.0.1:<พอร์ตตาม §1>` เท่านั้น

### 3.4 mock-ai (`hw/app/mock-ai/` · B07)

- Node 22 ไม่มี dependency (`node:http` + `Request.formData()`) · ฟังที่ `MOCK_PORT` · ใช้ `MOCK_DELAY_MS` ต่อคำขอ (หน่วงก่อนตอบ ทั้งคำตอบ 200 และ 500)
- อ่าน `filename` ของ part `file` แล้วใช้ basename แบบตัวพิมพ์เล็ก:
  - มี `poison` → 500 ทุกครั้ง
  - มี `fail2` → 500 เมื่อ attempt ≤ 2 · attempt = header `X-Attempt` (จำนวนเต็ม) · ถ้าไม่มี header ใช้ตัวนับภายในตาม `X-Item-Id` หรือชื่อไฟล์
  - จำนวนรถ: regex `/(?:^|[^a-z0-9])c(\d{1,3})_b(\d{1,3})_t(\d{1,3})(?!\d)/i` (ครั้งแรกที่พบ) · ข้อความต่อท้ายได้ เช่น `c12_b1_t3_a.jpg` · ไม่พบ → `c5_b0_t0`
- `raw.boxes`: สร้าง car/bus/truck ตามจำนวน · `conf` กำหนดแน่นอนจากชื่อไฟล์และลำดับกรอบ อยู่ในช่วง 0.3000–0.9900 (ไม่คงที่) · `xyxy` อยู่ในขอบภาพ (อ่านขนาดจาก header ได้ก็ใช้ ไม่ได้ใช้ `MOCK_IMGSZ`) · เพิ่ม **กรอบหลอก 1 กรอบ** `cls="car"` `conf=0.1200` (ต่ำกว่า `conf_threshold` จึงไม่ถูกนับ) เพื่อทดสอบ `countAnswer`
- ตอบ `{"tag": STUDENT_TAG, "model": "mock", "raw": {...}}` · ตรวจ Bearer เมื่อมี env `AI_API_KEY`
- mock **ไม่** ตัดสินสถานะและไม่ดู R4 · ฟังก์ชันแยกชื่อไฟล์อยู่ใน `hw/app/mock-ai/mock-rules.mjs` (export `mockParse` · `mockHttpStatus`) เพื่อรัน vector scope `mock`

### 3.5 serve บนเครื่องที่เช่า (`hw/app/ai/serve/` · B10)

- FastAPI + micro-batching ต่อ process · ใช้ endpoint และคำตอบตาม §3.2 ทุกตัวอักษร · `conf` ของ Ultralytics ตั้ง 0.10 · ส่งกรอบทุกกรอบที่ ≥ 0.10
- ตรวจ `Authorization: Bearer` เมื่อมี `AI_API_KEY` · ไม่ใส่ header `X-Request-Id` / `X-Upstream` ในคำตอบเอง (NGINX ใส่)
- สลับ baseline ↔ trained ด้วยการเปิด process ใหม่ (`MODEL_KIND` + `WEIGHTS`) · `CONF_THRESHOLD` · `IMGSZ` · `NMS_IOU` เดียวกัน

---

## 4. ตาราง DB และ Outbox (PostgreSQL 16 · `hw/app/web/db/schema.sql` · B04)

`schema.sql` เป็น idempotent (`CREATE TABLE IF NOT EXISTS`) · web รัน migrate ตอนเริ่ม แล้ว seed บัญชีและแถว `dispatcher_state` · Outbox = แถวใน `items` ที่ `status='QUEUED'` (ไม่มีโบรกเกอร์ข้อความ)

| ตาราง | คอลัมน์ (ชนิด · ข้อบังคับ) |
|---|---|
| `users` | `id serial PK` · `username text UNIQUE NOT NULL` · `password_hash text NOT NULL` · `role text NOT NULL CHECK (role IN ('staff','reviewer','admin'))` · `unit text NULL CHECK (unit IN ('U1','U2'))` · `created_at timestamptz DEFAULT now()` |
| `batches` | `id bigserial PK` · `user_id int REFERENCES users` · `unit text NOT NULL` · `urgent boolean NOT NULL` · `n_items int NOT NULL CHECK (n_items BETWEEN 1 AND 30)` · `created_at timestamptz NOT NULL DEFAULT now()` |
| `items` | `id bigserial PK` · `batch_id bigint REFERENCES batches ON DELETE CASCADE` · `unit text NOT NULL` · `urgent boolean NOT NULL` · `item_label text NOT NULL` (ชื่อไฟล์เดิม = `data-item`) · `mime text NOT NULL` (`image/jpeg` / `image/png`) · `bytes int NOT NULL` · `width int NULL` · `height int NULL` · `received_at timestamptz NOT NULL DEFAULT now()` · `status text NOT NULL DEFAULT 'QUEUED' CHECK (status IN ('QUEUED','PROCESSING','OK','WARN','ALERT','INVALID','ERROR'))` · `original_status text NULL CHECK (original_status IN ('OK','WARN','ALERT','INVALID','ERROR'))` · `seq int NULL UNIQUE` · `attempts int NOT NULL DEFAULT 0 CHECK (attempts BETWEEN 0 AND 3)` · `request_id text NULL` · `upstream text NULL` · `raw jsonb NULL` · `answer jsonb NULL` · `error text NULL` · `picked_at timestamptz NULL` · `finished_at timestamptz NULL` · `updated_at timestamptz NOT NULL DEFAULT now()` |
| `item_files` | `item_id bigint PK REFERENCES items ON DELETE CASCADE` · `data bytea NOT NULL` |
| `attempts` | `id bigserial PK` · `item_id bigint REFERENCES items ON DELETE CASCADE` · `attempt_no int NOT NULL CHECK (attempt_no BETWEEN 1 AND 3)` · `t_send timestamptz` · `t_recv timestamptz` · `http_status int` (0 = เชื่อมต่อไม่ได้/timeout) · `request_id text` · `x_upstream text` · `ok boolean NOT NULL` · `error text` · `UNIQUE (item_id, attempt_no)` |
| `overrides` | `id bigserial PK` · `item_id bigint REFERENCES items ON DELETE CASCADE` · `old_status text NOT NULL` · `new_status text NOT NULL` · `reason text NOT NULL` · `by_user_id int REFERENCES users` · `at timestamptz NOT NULL DEFAULT now()` |
| `dispatcher_state` | `id int PK CHECK (id = 1)` · `paused boolean NOT NULL DEFAULT false` · `urgent_streak int NOT NULL DEFAULT 0` · `last_seq int NOT NULL DEFAULT 0` · `updated_at timestamptz NOT NULL DEFAULT now()` |

ดัชนี: `items_outbox_idx ON items (urgent, received_at, id) WHERE status = 'QUEUED'` · `items_pending_idx ON items (urgent, status)` · `items_unit_idx ON items (unit, id DESC)` · `attempts_item_idx ON attempts (item_id)`

ความสัมพันธ์: `users 1—n batches 1—n items` · `items 1—1 item_files` · `items 1—n attempts` (≤ 3) · `items 1—n overrides` · `dispatcher_state` มี 1 แถว

### 4.1 การทำงานของ Outbox / Dispatcher (G3–G6)

| ขั้น | SQL / ตรรกะ | กติกา |
|---|---|---|
| รับชุด | ตรวจตาม D6 · ชุดปกติ: `BEGIN; SELECT pg_advisory_xact_lock(4206); SELECT count(*) AS p FROM items WHERE NOT urgent AND status IN ('QUEUED','PROCESSING');` → `g6Check(p, n, false)` → ผ่านจึง INSERT `batches` + `items` (`QUEUED`) + `item_files` → `COMMIT` · ชุดด่วนไม่นับ/ไม่ถูกปฏิเสธด้วย G6 | G1 G2 G3 G6 |
| หยิบ (1 transaction) | `SELECT paused, urgent_streak, last_seq FROM dispatcher_state WHERE id=1 FOR UPDATE` → ถ้า `paused` จบ · หา `urgentWaiting` / `normalWaiting` (EXISTS `QUEUED`) → `g4Next(...)` → `SELECT id FROM items WHERE status='QUEUED' AND urgent=$pick ORDER BY received_at, id LIMIT 1 FOR UPDATE SKIP LOCKED` → `UPDATE items SET status='PROCESSING', seq=COALESCE(seq, last_seq+1), picked_at=COALESCE(picked_at, now())` → `UPDATE dispatcher_state SET urgent_streak=<ใหม่>, last_seq=<ใหม่>` → `COMMIT` | G4 · ล็อกแถว state ทำให้การหยิบเรียงกันแม้มีหลาย worker |
| ส่ง | ก่อนส่งแต่ละครั้ง `UPDATE items SET attempts=attempts+1 WHERE id=$1 AND status='PROCESSING' RETURNING attempts` → `POST /predict` พร้อม `X-Attempt` → INSERT `attempts` 1 แถว | G5 |
| ผลแต่ละครั้ง | `g5AfterAttempt(attempt, ok)` → `SUCCESS` · `RETRY` (รอ `RETRY_BACKOFF_MS` แล้วส่งใหม่ใน worker เดิม) · `ERROR` | G5 ไม่มีครั้งที่ 4 |
| บันทึกผล | สำเร็จ: `answer=countAnswer(raw)` · `s=decideStatus(answer, width, height)` · ไม่สำเร็จครบ 3: `s='ERROR'` → `UPDATE items SET status=s, original_status=s, raw, answer, request_id, upstream, error, finished_at=now() WHERE id=$1 AND status='PROCESSING'` | R1–R4 · G7 |
| แก้ผล | `BEGIN; SELECT … FOR UPDATE` → ต้องเป็นสถานะสุดท้าย → `g8Reason(reason, role)` → INSERT `overrides(old_status=status, new_status)` → `UPDATE items SET status=new` (`original_status` ไม่เปลี่ยน) | G8 |
| reset | `TRUNCATE overrides, attempts, item_files, items, batches;` (ไม่ RESTART IDENTITY) → `UPDATE dispatcher_state SET paused=false, urgent_streak=0, last_seq=0` | test API |
| เริ่ม process | `PROCESSING` ที่ `attempts < 3` → `QUEUED` (คง `seq`) · `PROCESSING` ที่ `attempts = 3` → `ERROR` (`error='interrupted'`) | ทนต่อการรีสตาร์ต |

- `P` ของ `telemetry-pending` ใช้ SQL เดียวกับ G6
- ค่า `request_id` · `upstream` ของ `items` = ค่าของครั้งล่าสุด · ทุกครั้งอยู่ใน `attempts`
- Dispatcher รับ `db` · `rules` · `fetch` · `config` แบบ inject เพื่อให้ทดสอบด้วย DB ปลอมได้ (`node --test` ไม่ต้องมี PostgreSQL)

---

## 5. `data-testid` และ `data-*` ทั้งหมด (B06 เขียน · B13/B14 และชุดทดสอบของผู้สอนใช้)

UI ภาษาไทยทั้งหมด · element ของ error (`login-error` `submit-error` `override-error`) **แสดงเฉพาะเมื่อมีข้อความ** · ค่า `data-*` เป็น string ตามตาราง (ว่าง = `""`)

### 5.1 ตามหน้า (ตายตัวจาก WEB-SPEC §4)

| หน้า | path | `data-testid` | element / พฤติกรรม |
|---|---|---|---|
| เข้าสู่ระบบ | `/login` | `login-username` | `<input>` ชื่อผู้ใช้ |
| | | `login-password` | `<input type="password">` |
| | | `login-submit` | ปุ่ม submit ของ `<form>` (กด Enter ได้) → สำเร็จไปหน้าแรกของบทบาท |
| | | `login-error` | ข้อความเมื่อรหัสผิด |
| ส่งงาน | `/submit` | `submit-files` | `<input type="file" multiple>` (ไม่มี `submit-text` เพราะโจทย์เป็นภาพ) |
| | | `submit-urgent` | `<input type="checkbox">` ด่วนทั้งชุด |
| | | `submit-send` | ปุ่มส่ง → `POST /api/batches` |
| | | `submit-error` | ข้อความเมื่อถูกปฏิเสธ (G1 G2 G3 G6 · 429 แสดงจำนวนวินาทีของ `Retry-After`) |
| ผล | `/results` | `result-row` | 1 แถวต่อ 1 รายการ · ใหม่อยู่บน · ไม่แบ่งหน้า (≥ 300 แถว) · โหลดซ้ำอัตโนมัติทุก 1 วินาที |
| | | `override-open` | ปุ่มในแถว · **มีใน DOM เฉพาะ `reviewer`** · disabled เมื่อยังไม่ได้สถานะสุดท้าย |
| แก้ผล | กล่องโต้ตอบ | `override-status` | `<select>` ค่า option = `OK` `WARN` `ALERT` `INVALID` |
| | | `override-reason` | `<textarea>` หรือ `<input>` |
| | | `override-submit` | ปุ่มยืนยัน → `POST /api/items/:id/override` · สำเร็จปิดกล่องและแถวอัปเดต |
| | | `override-error` | ข้อความเมื่อถูกปฏิเสธ (G8) |
| รายงานรายวัน | `/report` | `report-date` | `<input type="date">` ค่าเริ่ม = วันนี้ Asia/Bangkok (`YYYY-MM-DD`) · เปลี่ยนแล้วโหลดใหม่ |
| | | `report-row` | 2 แถว: `U1` แล้ว `U2` (D14) |
| | | `report-export-csv` | `<a href="/api/report.csv?date=<วันที่เลือก>" download>` |
| สถานะระบบ | `/telemetry` | `telemetry-pending` | ข้อความภายในเป็น **ตัวเลขล้วน** = P (ปกติ `QUEUED`+`PROCESSING`) · โหลดซ้ำทุก 1 วินาที |
| | | `upstream-row` | 1 แถวต่อ upstream (`AI_UPSTREAMS` + ที่อยู่อื่นที่เคยเห็น) เรียงตามที่อยู่ |
| ทุกหน้า | — | `build-stamp` | ท้ายหน้า (รวม `/login` และหน้า 403) |

### 5.2 แอตทริบิวต์

| element | แอตทริบิวต์ | ค่า |
|---|---|---|
| `result-row` | `data-item` | `items.item_label` (ชื่อไฟล์เดิม เช่น `c12_b1_t3_a.jpg`) |
| | `data-unit` | `U1` / `U2` |
| | `data-urgent` | `true` / `false` |
| | `data-status` | `QUEUED` `PROCESSING` `OK` `WARN` `ALERT` `INVALID` `ERROR` (หลังแก้ผล) |
| | `data-original-status` | สถานะที่กติกาตัดสิน (D8) · `""` ก่อนได้สถานะสุดท้าย |
| | `data-seq` | เลขการหยิบครั้งแรก เริ่ม 1 · `""` เมื่อยังไม่ถูกหยิบ |
| | `data-attempts` | `0`–`3` |
| | `data-upstream` | `X-Upstream` ของครั้งล่าสุดตามที่ได้รับ · `""` เมื่อไม่มี |
| | `data-request-id` | `X-Request-Id` ของครั้งล่าสุด · `""` เมื่อไม่มี |
| | `data-id` (เพิ่มเอง) | `items.id` |
| `report-row` | `data-unit` | `U1` / `U2` |
| | `data-ok-rate` | `g9OkRate(...).text` เช่น `90.0` หรือ `NA` |
| | `data-alert` | `red` / `none` (`g10Alert`) |
| | `data-total` · `data-n-ok` · `data-n-warn` · `data-n-alert` · `data-n-invalid` · `data-n-error` | จำนวนเต็ม |
| | `data-date` (เพิ่มเอง) | `YYYY-MM-DD` |
| `upstream-row` | `data-upstream` | ที่อยู่เดี่ยว เช่น `127.0.0.1:8201` (ค่าเดียวกับใน `X-Upstream`) |
| | `data-state` | `up` / `down` (`upstreamStates` §8) |
| | `data-count` | จำนวนคำตอบ HTTP 200 ที่ upstream นี้เป็นผู้ตอบ ตั้งแต่ reset |
| `telemetry-pending` | `data-value` (เพิ่มเอง) | P |
| `build-stamp` | ข้อความ | `<STUDENT_TAG> · <AI_MODE> · <commit 7 ตัว> · <UTC YYYY-MM-DDTHH:MM:SSZ>` และโหมด GPU ต่อท้าย ` · vast:<VAST_INSTANCE_ID>` · เวลาเป็นของเซิร์ฟเวอร์ (จาก `/api/build`) เดินทุก 1 วินาที |
| | `data-tag` · `data-mode` · `data-commit` · `data-utc` · `data-instance` | ค่าเดียวกับข้อความ |

### 5.3 `data-testid` ที่เพิ่มเอง (ไม่บังคับ ถ้ามีต้องใช้ชื่อนี้)

`nav-user` (ชื่อผู้ใช้และบทบาท) · `nav-logout` · `submit-ok` (ข้อความ "รับแล้ว N ภาพ" หลังส่งสำเร็จ · ล้างช่องเลือกไฟล์) · `results-empty` · `override-dialog` · `override-cancel` · `forbidden-message` · `telemetry-paused` (`data-paused="true|false"`) · `app-logo` (ภาพ `/roadcount-logo.png` ของ B03)

---

## 6. Schema ของไฟล์ผล

ทุกบรรทัด/ไฟล์มี `tag` = `STUDENT_TAG` · เวลาตาม §2.2 · JSON Lines = 1 JSON ต่อบรรทัด UTF-8 ขึ้นบรรทัดด้วย `\n` · เขียนลง `~/hw/results/` **ขณะรัน** (append + flush ต่อบรรทัด) · ห้ามสร้างทีหลังหรือแก้หลังลบเครื่อง

### 6.1 `predictions.jsonl` · `baseline_predictions.jsonl` (`results/quality/`) · `val_predictions.jsonl` (`results/train/`)

| ช่อง | ชนิด | ค่า |
|---|---|---|
| `tag` | string | ป้ายเครื่อง |
| `id` | string | `id` ใน `manifest.csv` (validation: `id` ใน `split.json`) |
| `model` | string | `baseline` / `trained` |
| `request_id` | string \| null | `X-Request-Id` ตามที่ได้รับ (`null` เมื่อไม่ได้ header) |
| `x_upstream` | string \| null | `X-Upstream` ตามที่ได้รับ (อาจมีหลายที่อยู่คั่นด้วย `, `) |
| `t_send` · `t_recv` | string | ISO 8601 ms `Z` · `t_recv` = ได้คำตอบครบ (หรือเวลาที่ล้ม) |
| `status` | integer | รหัส HTTP · `0` = เชื่อมต่อไม่ได้/timeout |
| `raw` | object | คำตอบ `raw` ของ upstream ตาม §3.2 · บรรทัด error = `{}` (D13) |
| `answer` | object \| null | `countAnswer(raw)` = `{"car","bus","truck"}` จำนวนเต็ม 0–999 · error = `null` |
| `truth` | object | **เฉพาะ** `val_predictions.jsonl`: จำนวนจากเฉลยของ Dataset (3 คลาสหลังแปลง) |
| `error` | string \| null | สาเหตุเมื่อไม่สำเร็จ (`http_500` · `timeout` · `bad_response` · `connect: …`) |

- 1 บรรทัดต่อ 1 `id` ครบตาม `manifest.csv` ไม่ซ้ำ · ส่งตาม `ORDER` · พร้อมกัน 4 คำขอ · 1 คำขอต่อรายการ ไม่ส่งซ้ำ ไม่ตัดบรรทัด error · baseline ก่อน trained
- `val_predictions.jsonl` มีทั้ง `baseline` และ `trained` (458 + 458 บรรทัด) ยิงผ่าน NGINX แบบเดียวกัน
- ตัวอย่าง: ดู EVIDENCE-AND-SERVING.md "schema ของ predictions.jsonl" (ใช้ตรงตามนั้น)

### 6.2 `results/serving/loadgen_raw.jsonl` (1 บรรทัดต่อทุกคำขอ รวม warm-up และ error)

| ช่อง | ชนิด | ค่า |
|---|---|---|
| `tag` | string | ป้ายเครื่อง |
| `config` | string | `c1` · `c2` · `c3` · `failover` |
| `n` | integer | จำนวนผู้ใช้พร้อมกันของขั้น (failover = `N_f`) |
| `run` | integer | รอบของขั้นนั้น เริ่ม 1 (hw_checker ใช้รอบแรก) |
| `user` | integer | ผู้ใช้จำลอง เริ่ม 0 |
| `item_id` | string | `ORDER[(user + j) % len(ORDER)]` |
| `level_start` | string | เวลาเริ่มขั้น (ก่อน warm-up 10 วินาที) · failover = `t0_utc` |
| `t_start` · `t_first` · `t_end` | string \| null | ส่ง · byte แรกของคำตอบ · จบ (`null` เมื่อไม่เกิด) |
| `request_id` · `x_upstream` | string \| null | ตามที่ได้รับ · ไม่ได้ header → `null` |
| `status` | integer | รหัส HTTP · `0` = timeout / เชื่อมต่อไม่ได้ |
| `error` | string \| null | error ตามนิยาม (HTTP ≠ 200 · timeout 60 วินาที · เชื่อมต่อไม่ได้) |

- ขั้น N: `1, 2, 4, 8, 16, 32, 48, 64, 96, 128, 192, 256` · warm-up 10 วินาที + วัด 60 วินาที · closed-loop think time 0 · หยุดเมื่อไม่ผ่าน SLO 2 ขั้นติดกัน · ห้ามเพิ่มช่องอื่น (แทร็ก A ไม่มี `completion_tokens` / `stream_broken`)

### 6.3 `results/serving/summary.json`

```json
{"tag": "hw-12a-xxxxxx",
 "slo": {"p95_ms": 500, "error_rate_pct": 1.0},
 "c1": {"capacity": 8, "levels": [
   {"n": 1, "run": 1, "requests": 1200, "error_rate_pct": 0.0, "throughput_rps": 20.0, "p95_ms": 61.0, "pass": true}]},
 "c2": {"capacity": 0, "levels": []},
 "c3": {"capacity": 0, "levels": []},
 "failover": {"n_users": 0, "errors_0_30": 0, "errors_30_40": 0, "errors_40_90": 0, "pass": true}}
```

(ตัวเลขในตัวอย่างไม่ใช่ผลจริง)

| key | นิยาม (เหมือน hw_checker · คำนวณจาก `loadgen_raw.jsonl` เท่านั้น) |
|---|---|
| `slo` | `p95_ms` ≤ 500 **และ** `error_rate_pct` < 1.0 |
| `levels[]` | 1 รายการต่อ (`n`, `run`) ที่รัน · `requests` = คำขอที่ `t_start` ∈ [`level_start`+10 s, `level_start`+70 s) · `error_rate_pct` = error ÷ `requests` × 100 · `throughput_rps` = สำเร็จ ÷ 60 · `p95_ms` = nearest-rank `xs[ceil(0.95·len)−1]` ของ `latency_ms = t_end − t_start` ของคำขอที่สำเร็จ (`null` เมื่อไม่มี) · `pass` = ตาม `slo` (`requests = 0` → `pass=false`) |
| `capacity` | N สูงสุดของ `run = 1` ที่ `pass` · ไม่มี = 0 |
| `failover` | `n_users = max(1, floor(c3.capacity × 0.5))` · error ของคำขอที่ `t_start − t0` ∈ [0,30) · [30,40) · [40,90) วินาที (คำขอที่เริ่มก่อนวินาทีที่ 30 แต่ยังไม่จบตอนหยุด upstream นับเข้า [30,40)) · `pass` = `errors_40_90 == 0` |

- เขียนตัวเลขแบบไม่ปัด (float เต็ม) เพื่อให้ต่างจาก hw_checker ไม่เกิน 1% · ความจุและจำนวน error ต้องเท่ากันพอดี

### 6.4 `results/serving/failover_timeline.json`

```json
{"tag": "hw-12a-xxxxxx", "t0_utc": "2026-12-20T09:00:00.000Z", "stop_utc": "2026-12-20T09:00:30.012Z",
 "restart_utc": "2026-12-20T09:01:30.400Z", "stopped_upstreams": ["127.0.0.1:8201", "127.0.0.1:8202"], "n_users": 8}
```

- `stop_utc` = วินาทีที่ 30 ±2 · หยุด **ทุก** process ของกลุ่ม GPU 1 (82xx) · `restart_utc` ≥ `t0_utc` + 90 วินาที · `stopped_upstreams` = ที่อยู่ที่หยุดจริง

### 6.5 ไฟล์อื่นที่เกี่ยวข้อง (รูปแบบเต็มอยู่ใน FORMATS-AND-REPO.md)

| ไฟล์ | สรุปรูปแบบ |
|---|---|
| `nginx_access.log` | `$request_id\|$msec\|$upstream_addr\|$upstream_response_time\|$request_time\|$status\|$request_method\|$uri\|hw-12a-<nonce6>` |
| `results/train/train-log.csv` | `tag,ts_utc,step,epoch,train_loss,lr,gpu_mem_mb` (1 บรรทัดต่อ optimizer step) |
| `results/train/val-log.csv` | `tag,ts_utc,epoch,step,val_loss,val_metric` (`val_metric` = mAP50 ระหว่างเทรน) |
| `results/train/split.json` | `{"train":[{"id","sha256"}…2634], "val":[{"id","sha256"}…458]}` |
| `results/train/train-config.json` | `tag` `base_model` `method`=`finetune` `seed` `epochs` `batch_size` `learning_rate` `image_size` `gpus`=1 `conf_threshold` `selected_checkpoint` (+ `nms_iou` ถ้าปรับ) |
| `results/train/model-card.json` | `tag` `base_model` `train_seconds` `best_epoch` `files[{name,sha256,bytes}]` |
| `results/train/class-map.json` | `{"classes":{"0":"car","1":"bus","2":"truck"},"category_to_class":{"5":0,"1":1,"3":1,"4":1,"7":1,"2":2,"6":2,"8":2,"9":2,"10":2,"11":2,"12":2}}` (category อื่นทิ้ง และระบุใน `DATA-CARD.md`) |
| `results/train/select-sweep.csv` | `checkpoint,epoch,conf_threshold,imgsz,nms_iou,status_agreement,wape_car,wape_bus,wape_truck` |

---

## 7. แผนที่ไฟล์ → บล็อกเจ้าของ

แก้ได้เฉพาะไฟล์ของบล็อกตัวเอง · พบข้อบกพร่องในไฟล์ของบล็อกอื่น → `BOARD:` (ยกเว้น B14 แก้บั๊กที่ทดสอบพบได้และบันทึกใน `TEST-REPORT.md`) · ไฟล์ `.gitkeep` ในโครงเป็นของ B01 ปล่อยไว้ได้

| path | เจ้าของ | หมายเหตุ |
|---|---|---|
| `hw/docs/CONTRACT.md` · `hw/app/.env.example` · `hw/**/.gitkeep` | B01 | `.env.example`: B05/B07 เพิ่ม key ต่อท้ายได้ตาม §2.1 |
| `hw/docs/USER-STORIES.md` · `REQUIREMENTS.md` · `DESIGN.md` · `TEST-DATA.md` · `BUGS-SECRET.md` | B02 | |
| `hw/app/web/public/roadcount-logo.png` · `hw/app/web/public/empty-state.png` | B03 | |
| `hw/app/web/lib/rules.mjs` · `lib/image-meta.mjs` · `lib/db.mjs` · `lib/outbox.mjs` · `lib/dispatcher.mjs` · `lib/ai-client.mjs` · `hw/app/web/db/schema.sql` · `hw/app/web/test/rules.test.mjs` · `test/rules-vectors.test.mjs` · `test/image-meta.test.mjs` · `test/dispatcher.test.mjs` · `hw/test/vectors/rules-vectors.json` | B04 | `rules.mjs` `image-meta.mjs` `outbox.mjs` `dispatcher.mjs` ไม่มี dependency ภายนอก · `db.mjs` เท่านั้นที่ import `pg` |
| `hw/app/web/server.mjs` · `lib/active-rules.mjs` · `lib/auth.mjs` · `lib/api.mjs` · `lib/api/*.mjs` · `lib/multipart.mjs` · `lib/report.mjs` · `lib/telemetry.mjs` · `lib/buildinfo.mjs` · `hw/app/web/package.json` · `package-lock.json` · `Dockerfile` · `.dockerignore` · `hw/app/web/test/api*.test.mjs` | B05 | `package.json` มี `next` (^14.2.25) · `react` / `react-dom` (18.3.1) · `pg` · `busboy` ตั้งแต่ต้น · scripts: `build`=`next build` · `start`=`node server.mjs` · `test`=`node --test test/` · `NEXT_DISABLED=1` รันเฉพาะ API (ใช้ในชุดทดสอบ) |
| `hw/app/web/pages/**` · `components/**` · `styles/**` · `next.config.mjs` | B06 | ไม่เพิ่ม dependency (ต้องการ → `BOARD:` ถึง B05) · CSS ล้วน |
| `hw/app/docker-compose.yml` · `hw/app/nginx/**` · `hw/app/mock-ai/**` · `hw/app/web/lib/bug-rules.mjs` | B07 | |
| `hw/app/ai/train/**` | B08 | สร้างไฟล์ `results/train/` ตอนรันบนเครื่องที่เช่า (ยกเว้น `class-map.json` ที่สร้างได้ทันที) |
| `hw/app/ai/eval/**` (`evaluate.py` · `rules.py` · `metrics.py` · `compare.py` · `test_*.py`) | B09 | เขียน `results/quality/*.jsonl` · `results/train/val_predictions.jsonl` ตอนรันจริง |
| `hw/app/ai/serve/**` (`serve.py` · `nginx/*.conf.tpl` · `start_cluster.sh` · `stop_group.sh` · `setup_rented.sh` · `requirements.txt` · `test_*.py`) | B10 | `results/serving/nginx*.conf` เป็นสำเนาที่ใช้จริง (ไม่มี key) |
| `hw/app/ai/loadgen/**` (`loadgen.py` · `failover.py` · `summarize.py` · `selfcheck.py` · `test_*.py`) | B11 | เขียน `results/serving/loadgen_raw.jsonl` · `summary.json` · `failover_timeline.json` ตอนรันจริง |
| `hw/app/dashboard/**` | B12 | storage state อ่าน path จาก env เท่านั้น ห้ามอยู่ใน repo |
| `hw/test/TEST-PLAN.md` · `hw/test/CHARTERS.md` | B13 | |
| `hw/test/e2e/**` · `hw/test/EXPLORATION.md` · `TEST-REPORT.md` · `BUG-HUNT.md` · `PLAN-REVIEW.md` · `hw/test/evidence/**` · `hw/evidence/gif/TC-*.gif` · `hw/DELIVERY.md` · `hw/PROMPTS.md` · `hw/plan/rubric-check.md` · `README.md` · `submission.json` | B14 | **ห้ามเปิด** `BUGS-SECRET.md` และ `bug-rules.mjs` ก่อนรัน BUG-HUNT |
| `hw/plan/blocks.json` · `PLAN.md` · `REPORT.md` · `dag.png` · `gantt-plan.png` · `gantt-actual.png` · `hw/agent-team/*` · `hw/results/answers/**` | ผู้ควบคุม | คัดลอกจาก `/workspace/plans/id12-roadcount-a/` และโฟลเดอร์ run ของ agent-team |
| `hw/results/**` ที่เป็นผลรันจริง · `hw/results/deploy/E2E.md` · `hw/results/cost.md` · `hw/results/serving/SERVING.md` · `hw/results/train/COMPARE.md` · `hw/evidence/gif/gpu-*.gif` · `hw/app/logs/*.log` | เจ้าของงาน (ช่วง GPU) | **agent ห้ามสร้างผลทดลอง/หลักฐานปลอม** · ใช้สคริปต์ของ B08–B12 สร้าง |

---

## 8. Interface ฟังก์ชันกติกา R1–R4 · G1–G12 และ test vectors

- JS: `hw/app/web/lib/rules.mjs` (B04) · ES module ไม่มี dependency · ฟังก์ชันล้วน ไม่อ่าน env ไม่แตะ DB
- Python: `hw/app/ai/eval/rules.py` (B09) · stdlib เท่านั้น · Python ≥ 3.10 · ฟังก์ชันชื่อ snake_case ตามคอลัมน์ "vector `fn`"
- ทุกฟังก์ชันรับอาร์กิวเมนต์ **ตามตำแหน่ง** ตามลำดับในตาราง · object ที่คืนใช้ key แบบ snake_case **เหมือนกันทั้ง 2 ภาษา** เพื่อเทียบกับ vector ได้ตรง
- ค่าขอบที่เป็นทศนิยม/ร้อยละเทียบด้วยจำนวนเต็มเสมอ · จำนวนตัวอักษร = Unicode code point หลัง trim

### 8.1 ตารางฟังก์ชัน

| vector `fn` | JS (`rules.mjs`) | อาร์กิวเมนต์ → คืนค่า | กติกา |
|---|---|---|---|
| `count_answer` | `countAnswer` | `(raw)` → `{"car","bus","truck"}` · นับกรอบที่ `cls` ∈ 3 คลาส และ `round(conf×10000) ≥ round(conf_threshold×10000)` | `answer` |
| `r1` | `r1` | `(answer)` → T ≤ 15 `OK` · 16–30 `WARN` · ≥ 31 `ALERT` | R1 |
| `r2` | `r2` | `(answer)` → `WARN` เมื่อ T ≥ 1 และ H×100 > 40×T · ไม่เข้า → `null` | R2 |
| `r3` | `r3` | `(answer)` → `ALERT` เมื่อ `truck` ≥ 8 · ไม่เข้า → `null` | R3 |
| `r4` | `r4` | `(width, height)` → `INVALID` เมื่อ min(w,h) < 320 หรือ w/h เป็น `null` · ไม่เข้า → `null` | R4 |
| `g7_pick` | `g7Pick` | `(statuses[])` → ตัวที่สำคัญที่สุด `INVALID` > `ALERT` > `WARN` > `OK` (ข้าม `null`) | G7 |
| `status_from_counts` | `statusFromCounts` | `(answer)` → `g7Pick([r1, r2, r3])` (ไม่ใช้ R4 · ใช้กับตัวชี้วัด) | R1–R3 · G7 |
| `decide_status` | `decideStatus` | `(answer, width, height)` → `g7Pick([r1, r2, r3, r4])` | R1–R4 · G7 |
| `g1_batch_size` | `g1BatchSize` | `(n)` → `{"ok","code"}` · n < 1 `G1_EMPTY` · n > 30 `G1_TOO_MANY` | G1 |
| `g2_item` | `g2Item` | `(name, bytes, magic_hex)` → `{"ok","code"}` · ผิดชนิดตาม D5 `G2_TYPE` · bytes > 5242880 `G2_SIZE` (ตรวจชนิดก่อนขนาด) · `magic_hex` = 8 ไบต์แรกเป็น hex ตัวเล็ก | G2 |
| `g3_urgent` | `g3Urgent` | `(n, urgent)` → `{"ok","code"}` · urgent และ n > 5 `G3_URGENT_LIMIT` | G3 |
| `g4_next` | `g4Next` | `(urgent_waiting, normal_waiting, urgent_streak)` → `{"pick": "urgent"\|"normal"\|null, "urgent_streak"}` · มีด่วนรอ และ (ไม่มีปกติรอ หรือ streak < 4) → `urgent`, streak+1 · ไม่เช่นนั้นมีปกติรอ → `normal`, 0 · ไม่มีอะไร → `null`, streak เดิม | G4 |
| `g4_sequence` | `g4Sequence` | `(queue[{"id","urgent"}] ตามลำดับที่รับ, urgent_streak)` → `[id…]` ตามลำดับการหยิบ (ทุกรายการรออยู่ก่อนเริ่ม) | G4 |
| `g5_after_attempt` | `g5AfterAttempt` | `(attempt, ok)` → `"SUCCESS"` · `"RETRY"` (ไม่สำเร็จและ attempt < 3) · `"ERROR"` (ไม่สำเร็จและ attempt ≥ 3) | G5 |
| `g6_check` | `g6Check` | `(pending, n, urgent)` → `{"ok","http","retry_after"}` · ด่วน → ok 201 · P+n ≤ 200 → ok 201 · ไม่เช่นนั้น 429 และ `retry_after = max(60, ceil((P+n−200)/8)×60)` (ok → `retry_after: null`) | G6 |
| `code_point_length` | `codePointLength` | `(s)` → จำนวน code point หลัง trim | G2 G8 |
| `g8_reason` | `g8Reason` | `(reason, role)` → `{"ok","code"}` · role ≠ `reviewer` `G8_FORBIDDEN` · ความยาว < 10 `G8_REASON_SHORT` | G8 |
| `g9_ok_rate` | `g9OkRate` | `(ok, warn, alert)` → `{"x10","text"}` · D = ok+warn+alert · D = 0 → `{"x10": null, "text": "NA"}` · `x10 = floor((ok×2000 + D) / (2×D))` (ปัดครึ่งขึ้น) · `text = floor(x10/10) + "." + (x10 % 10)` | G9 |
| `g10_alert` | `g10Alert` | `(x10)` → `"red"` เมื่อ x10 ≠ null และ x10 < 700 · ไม่เช่นนั้น `"none"` | G10 (เกณฑ์ 70.0) |
| `g11_header` | `g11Header` | `()` → `"date,unit,total,ok,warn,alert,invalid,error,ok_rate"` | G11 |
| `g11_row` | `g11Row` | `(row{date,unit,total,ok,warn,alert,invalid,error,ok_rate})` → บรรทัด CSV ตามลำดับคอลัมน์ G11 | G11 |
| `g12_can` | `g12Can` | `(role, action)` → bool · action ∈ `submit` `view_results` `view_all_units` `override` `view_report` `view_telemetry` (ตารางด้านล่าง) | G12 |
| `bangkok_date` | `bangkokDate` | `(iso_utc)` → `YYYY-MM-DD` ตาม UTC+7 | G9 |
| `attempt_upstream_outcomes` | `attemptUpstreamOutcomes` | `(x_upstream, http_status)` → `[{"upstream","ok"}]` · แยกด้วย `,` (และ ` : `) · ทุกตัวยกเว้นตัวสุดท้าย ok=false · ตัวสุดท้าย ok = (status == 200) · `null`/`""`/`-` → `[]` | telemetry |
| `upstream_states` | `upstreamStates` | `(now_ms, upstreams[{"upstream","last_attempt_ok","last_ok_ms"}])` → `{"<addr>": "up"\|"down"}` · `down` เมื่อ `last_attempt_ok == false` หรือ (ไม่มีคำตอบสำเร็จใน 30 000 ms ล่าสุด **และ** มี upstream อื่นที่มี) · ห่าง = 30 000 ms พอดียังนับว่า "ใน 30 วินาที" | telemetry |

| action | `staff` | `reviewer` | `admin` |
|---|---|---|---|
| `submit` | ✓ | ✗ | ✗ |
| `view_results` | ✓ (หน่วยตัวเอง) | ✓ | ✗ |
| `view_all_units` | ✗ | ✓ | ✗ |
| `override` | ✗ | ✓ | ✗ |
| `view_report` | ✗ | ✓ | ✗ |
| `view_telemetry` | ✗ | ✗ | ✓ |

ค่าคงที่ (export `LIMITS` ทั้ง 2 ภาษา): `BATCH_MIN=1` `BATCH_MAX=30` `FILE_MAX_BYTES=5242880` `URGENT_MAX=5` `URGENT_STREAK_MAX=4` `MAX_ATTEMPTS=3` `ATTEMPT_TIMEOUT_MS=60000` `PENDING_CAP=200` `RETRY_AFTER_MIN_S=60` `REASON_MIN=10` `SHORT_SIDE_MIN=320` `OK_RATE_RED_X10=700` `UPSTREAM_STALE_MS=30000`

### 8.2 ไฟล์ vector: `hw/test/vectors/rules-vectors.json` (B04)

```json
{"version": 1,
 "sources": ["PROBLEM.md §5", "WEB-SPEC.md กติกากลาง G1–G12", "hw/docs/CONTRACT.md §8"],
 "cases": [
  {"id": "R1-16-eq", "rule": "R1", "scope": "rules", "fn": "decide_status",
   "args": [{"car": 16, "bus": 0, "truck": 0}, 640, 640], "expect": "WARN", "tc": "TC-R1-2", "note": "T = 16"}
 ]}
```

| ช่อง | ความหมาย |
|---|---|
| `id` | ไม่ซ้ำ |
| `rule` | `R1`–`R4` · `G1`–`G12` · `ANSWER` · `MOCK` · `METRIC` · `TELEMETRY` |
| `scope` | `rules` = JS `rules.mjs` และ Python `rules.py` ต้องผ่านทุกข้อ · `mock` = `hw/app/mock-ai/mock-rules.mjs` (`mock_parse(filename)` → `{"car","bus","truck","poison","fail2"}` · `mock_http_status(filename, attempt)` → 200/500) · `metric` = Python `metrics.py` (`status_agreement(answers, truths)` · `wape(answers, truths, cls)` → ทศนิยม 1 ตำแหน่งปัดครึ่งขึ้น · `answer=null` นับเป็นไม่ตรงและใช้ 0 ใน WAPE) |
| `fn` · `args` · `expect` | ผู้รันเรียก `fn(...args)` แล้วเทียบ deep-equal กับ `expect` |
| `tc` · `note` | รหัส Test Case ที่เกี่ยว (ถ้ามี) · คำอธิบาย |

ผู้รัน: JS `node --test hw/app/web/test/rules-vectors.test.mjs` (B04) · Python `python3 -m unittest discover -s hw/app/ai/eval -p "test_*.py"` (B09 · ไฟล์ `test_rules_vectors.py`) · mock `node --test hw/app/mock-ai/` (B07) · **ห้ามแก้ `expect` เพื่อให้ผ่าน** · B09 รัน vector scope `rules`+`metric` กับสำเนาของ B08 (`hw/app/ai/train/` ถ้ามีฟังก์ชันสถานะของตัวเอง) ด้วย และรายงานความต่างใน `BOARD:`

### 8.3 vector ขั้นต่ำ (B04 ต้องมีทุกข้อ เพิ่มได้ · บล็อกที่มาก่อน B04 ใช้ทดสอบได้ทันที)

`decide_status` (ภาพ 640 × 640 เว้นแต่ระบุ)

| answer (`car,bus,truck`) | ขนาด | คาด | ที่มา |
|---|---|---|---|
| 15,0,0 · 16,0,0 · 17,0,0 | 640×640 | `OK` · `WARN` · `WARN` | R1 T = 16 (TC-R1-1..3) |
| 30,0,0 · 31,0,0 · 32,0,0 | 640×640 | `WARN` · `ALERT` · `ALERT` | R1 T = 31 (TC-R1-4..6) |
| 7,3,0 · 6,4,0 · 5,5,0 | 640×640 | `OK` · `OK` · `WARN` | R2 40% (TC-R2-1..3) |
| 9,0,7 · 8,0,8 · 7,0,9 | 640×640 | `WARN` · `ALERT` · `ALERT` | R3 truck = 8 (TC-R3-1..3) |
| 5,0,0 | 640×319 · 640×320 · 640×321 | `INVALID` · `OK` · `OK` | R4 (TC-R4-1..3) |
| 2,0,8 | 640×319 | `INVALID` | G7 (TC-PRI-1) |
| 0,0,0 | 640×640 | `OK` | R2 ต้องมี T ≥ 1 |
| 5,0,0 | `null`×`null` | `INVALID` | D4 อ่านขนาดไม่ได้ |

`mock_parse`: `photo.jpg` → 5,0,0 (TC-MOCK-1) · `c12_b1_t3_a.jpg` → 12,1,3 · `C16_B0_T0.PNG` → 16,0,0 · `poison_c1_b0_t0.jpg` → poison · `c5_b0_t0_fail2.jpg` → fail2 · `mock_http_status`: fail2 attempt 1, 2, 3 → 500, 500, 200 · poison attempt 1–3 → 500

| fn | args → expect |
|---|---|
| `g1_batch_size` | 0 → `G1_EMPTY` · 1 → ok · 30 → ok · 31 → `G1_TOO_MANY` |
| `g2_item` | (`a.jpg`, 5242880, `ffd8ffe000104a46`) → ok · (`a.jpg`, 5242881, `ffd8ffe000104a46`) → `G2_SIZE` · (`a.png`, 100, `89504e470d0a1a0a`) → ok · (`a.gif`, 100, `4749463839610100`) → `G2_TYPE` · (`a.jpg`, 100, `0000000000000000`) → `G2_TYPE` · (`a.JPEG`, 100, `ffd8ffdb00430001`) → ok |
| `g3_urgent` | (5, true) → ok · (6, true) → `G3_URGENT_LIMIT` · (6, false) → ok |
| `g4_next` | (true, true, 3) → urgent, 4 · (true, true, 4) → normal, 0 · (true, false, 4) → urgent, 5 · (false, true, 2) → normal, 0 · (false, false, 1) → null, 1 |
| `g4_sequence` | ปกติ N1–N10 แล้วด่วน U1–U10 (streak 0) → `U1 U2 U3 U4 N1 U5 U6 U7 U8 N2 U9 U10 N3 N4 N5 N6 N7 N8 N9 N10` (V9) |
| `g5_after_attempt` | (1,false) → RETRY · (2,false) → RETRY · (3,true) → SUCCESS · (3,false) → ERROR |
| `g6_check` | (198,1,false) → ok (P+n = 199) · (190,10,false) → ok (P+n = 200) · (200,1,false) → 429, 60 · (200,8,false) → 429, 60 · (200,9,false) → 429, 120 · (200,5,true) → ok |
| `g7_pick` | [OK, WARN] → WARN · [WARN, ALERT, INVALID] → INVALID · [OK, null, null] → OK |
| `g8_reason` | (9 ตัว, reviewer) → `G8_REASON_SHORT` · (10 ตัว) → ok · (11 ตัว) → ok · ("␠␠abcdefghi␠␠", reviewer) → `G8_REASON_SHORT` (␠ = ช่องว่าง · หลัง trim เหลือ 9) · (10 ตัว, staff) → `G8_FORBIDDEN` · ข้อความไทยมีสระ/วรรณยุกต์ ที่ code point = 10 → ok |
| `g9_ok_rate` | (0,0,0) → null/`NA` · (9,1,0) → 900/`90.0` · (2,1,0) → 667/`66.7` · (1,15,0) → 63/`6.3` (ครึ่งขึ้น) · (7,3,0) → 700/`70.0` · (699,301,0) → 699/`69.9` · (701,299,0) → 701/`70.1` · (1,0,0) → 1000/`100.0` |
| `g10_alert` | 699 → red · 700 → none · 701 → none · null → none |
| `count_answer` | กรอบ conf 0.2500 กับ threshold 0.25 → นับ · 0.2499 → ไม่นับ · `cls` อื่น → ไม่นับ |
| `bangkok_date` | `2026-12-20T16:59:59.999Z` → `2026-12-20` · `2026-12-20T17:00:00.000Z` → `2026-12-21` |
| `upstream_states` | now = 100000: A(last_ok 95000, ok) · B(last_ok 60000, ok) → A up · B down · ทั้งคู่ไม่มีคำตอบ → up ทั้งคู่ · A(last_attempt_ok=false) → A down · B(last_ok 70000) กับ A(last_ok 99000) → B up (ห่าง 30 000 พอดี) |
| `status_agreement` / `wape` (`metric`) | ตัวอย่าง 4 ภาพของ PROBLEM.md §6 → 50.0 · car 7.5 · bus 0.0 · truck 9.1 |

### 8.4 การนับ `answer` ให้ตรงกันทุกที่

web (Dispatcher) · eval · selfcheck ใช้ `countAnswer` / `count_answer` เดียวกันเสมอ · serve ปัด `conf` 4 ตำแหน่ง จึงเทียบจำนวนเต็มได้ตรงกับการเทียบ float ของ hw_checker · ห้ามคำนวณ `answer` ด้วยสูตรอื่น

### 8.5 BUG_MODE

- `rules.mjs` export `makeRules(overrides = {})` → object ที่มีทุกฟังก์ชันใน §8.1 โดย `decideStatus` / `statusFromCounts` เรียก `r1`–`r4` / `g7Pick` **ผ่าน object นั้น** (override แล้วมีผลต่อการตัดสินจริง) · export `RULES = makeRules()` และฟังก์ชันเดี่ยวที่ถูกต้อง
- `hw/app/web/lib/bug-rules.mjs` (B07) export `BUG_OVERRIDES` = 3 key จาก `r1` `r2` `r3` `r4` `g3Urgent` `g4Next` `g5AfterAttempt` `g6Check` ที่ผิดเฉพาะที่ค่าขอบ ตามที่ B02 กำหนดใน `hw/docs/BUGS-SECRET.md` (สัญญานี้ **ไม่ระบุ** ว่าเป็นข้อใด เพื่อให้ B14 ล่าบั๊กแบบไม่รู้ล่วงหน้า)
- `hw/app/web/lib/active-rules.mjs` (B05): `export const rules = makeRules(process.env.BUG_MODE === "1" ? BUG_OVERRIDES : {})` · web และ Dispatcher ใช้ `rules` นี้เท่านั้น (D12)
- `BUGS-SECRET.md` แต่ละข้อมี: รหัสกติกา · ค่าขอบที่ถูก · พฤติกรรมที่ผิด · input ที่ค่าขอบ · ผลที่ถูก · ผลเมื่อ `BUG_MODE=1` · Test Case ที่ควรจับได้ · ถ้า B07 เริ่มก่อนไฟล์นี้มี ให้แจ้ง `BOARD:` (ไม่ระบุว่าเลือกข้อใด) แล้วรอหรือเลือกเองตามรูปแบบนี้
- Python mirror มีเฉพาะกติกาที่ถูก

---

## ภาคผนวก · บันทึกการเปลี่ยนแปลง

| ฉบับ | วันที่ | ผู้แก้ | เปลี่ยนอะไร |
|---|---|---|---|
| 1 | 2026-12-21 | B01 | ฉบับแรก |
