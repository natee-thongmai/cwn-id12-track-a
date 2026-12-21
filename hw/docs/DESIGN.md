# DESIGN · RoadCount (ข้อ 1 · แทร็ก A · เลขผู้สอบ 12)

อ่านคู่กับ [`REQUIREMENTS.md`](REQUIREMENTS.md) (FR · BR · NFR) และ [`CONTRACT.md`](CONTRACT.md) (สัญญาระดับโค้ดของทีม: ชื่อไฟล์ ตัวแปร env ชนิดคอลัมน์ ชื่อฟังก์ชัน) · ถ้าเอกสารนี้ขัดกับไฟล์โจทย์ ให้ยึดไฟล์โจทย์

| หัวข้อ | เนื้อหา | Requirement ที่รับ |
|---|---|---|
| §1 | สถาปัตยกรรม (Mermaid: Architecture) | FR-05 FR-07 FR-18 FR-21 · NFR-03 NFR-05 |
| §2 | ส่วนประกอบและหน้าที่ | ทุก FR |
| §3 | โครงข้อมูล (Mermaid: ER) | FR-05 FR-11 · NFR-06 NFR-07 |
| §4 | ลำดับการทำงานของ 1 ชุด (Mermaid: Sequence) | FR-03 – FR-09 |
| §5 | วงจรสถานะของรายการ (Mermaid: State) | FR-06 FR-09 FR-11 · G5 G7 G8 |
| §6 | API contract ของ Dispatcher ↔ NGINX ↔ upstream | FR-07 FR-18 FR-21 · NFR-04 NFR-06 |
| §7 | การออกแบบ Outbox และ Dispatcher (G3 · G4 · G5 · G6) | FR-03 FR-05 FR-06 FR-07 |
| §8 | การนับ `answer` และการตัดสินสถานะ (R1–R4 · G7) | FR-08 FR-09 |
| §9 | สิทธิ์ (G12) · รายงาน (G9–G11) · หน้าสถานะระบบ | FR-02 FR-10 – FR-14 |
| §10 | **ข้อกำหนดของเว็บเพื่อการตรวจ (5 ส่วน)** | FR-15 – FR-19 · NFR-05 |
| §11 | โหมด GPU บนเครื่องเช่า (serve · eval · loadgen · Failover) | FR-20 – FR-22 · NFR-01 – NFR-03 |
| §12 | การตัดสินใจออกแบบ (D1–D15) | — |

---

## 1. สถาปัตยกรรม

ระบบมี 2 โหมดที่ใช้ API contract เดียวกัน (§6): **โหมดจำลอง** (`AI_MODE=mock` · ทุก service อยู่ใน docker compose บนเครื่องเรา · ชุดทดสอบของผู้สอนใช้โหมดนี้) และ **โหมด GPU** (`AI_MODE=gpu` · web บนเครื่องเราเรียก NGINX บนเครื่องเช่า 2 GPU ผ่าน SSH tunnel)

```mermaid
flowchart LR
    subgraph CLIENTS["ผู้ใช้ผ่านเบราว์เซอร์"]
        STAFF["ผู้ส่งงาน<br/>staff1 U1 · staff2 U2"]
        REVIEWER["ผู้ตรวจทาน<br/>reviewer1"]
        ADMIN["ผู้ดูแลระบบ<br/>admin1"]
    end

    subgraph COMPOSE["docker compose · hw/app · โหมดจำลอง"]
        subgraph WEB["web · Node 22 · พอร์ต 3430"]
            PAGES["Next.js pages<br/>/login /submit /results /report /telemetry"]
            API["server.mjs<br/>/api/* · ตรวจสิทธิ์ G12"]
            RULES["active-rules.mjs<br/>R1-R4 · G1-G12 · BUG_MODE"]
            DISPATCHER["Dispatcher in-process<br/>DISPATCH_CONCURRENCY = 4"]
        end
        PG[("db · PostgreSQL 16<br/>items = Outbox")]
        subgraph NETNS["network namespace ของ nginx"]
            NGINX["nginx :8080<br/>least_conn · Bearer · log_format hw"]
            MOCK0["mock-ai-0<br/>127.0.0.1:8101"]
            MOCK1["mock-ai-1<br/>127.0.0.1:8201"]
        end
        LOGS[("hw/app/logs<br/>nginx_access.log · nginx_error.log")]
    end

    subgraph VAST["เครื่องเช่า Vast.ai · 1 โหนด 2 GPU · โหมด GPU"]
        GNGINX["nginx :8080<br/>least_conn · max_fails · fail_timeout"]
        subgraph GPU0["กลุ่ม GPU 0"]
            SERVE0["serve.py YOLO11s<br/>127.0.0.1:8101-8104"]
        end
        subgraph GPU1["กลุ่ม GPU 1"]
            SERVE1["serve.py YOLO11s<br/>127.0.0.1:8201-8204"]
        end
        TOOLS["evaluate.py · loadgen.py · failover.py"]
        RECORDER["recorder.py<br/>heartbeat ทุก 60 วินาที"]
        RESULTS[("~/hw/results")]
    end

    STAFF -->|"HTTP :3430"| PAGES
    REVIEWER -->|"HTTP :3430"| PAGES
    ADMIN -->|"HTTP :3430"| PAGES
    PAGES -->|"fetch /api/*"| API
    API --> RULES
    API -->|"INSERT QUEUED ในธุรกรรมเดียว"| PG
    DISPATCHER -->|"หยิบตาม G4 · บันทึกผล"| PG
    DISPATCHER --> RULES
    DISPATCHER -->|"POST /predict + Bearer + X-Attempt"| NGINX
    NGINX -->|"least_conn"| MOCK0
    NGINX -->|"least_conn"| MOCK1
    NGINX --> LOGS
    DISPATCHER -.->|"โหมด GPU · SSH tunnel :18080"| GNGINX
    GNGINX --> SERVE0
    GNGINX --> SERVE1
    TOOLS -->|"POST /predict ผ่าน NGINX เท่านั้น"| GNGINX
    GNGINX --> RESULTS
    TOOLS --> RESULTS
    RECORDER -->|"sha256 ของไฟล์ผล"| RESULTS
```

- `mock-ai-0` และ `mock-ai-1` ใช้ `network_mode: "service:nginx"` จึงฟังที่ `127.0.0.1:8101` และ `127.0.0.1:8201` ใน network namespace เดียวกับ NGINX · `X-Upstream` จึงมีรูปแบบเดียวกับโหมด GPU (81xx = กลุ่ม GPU 0 · 82xx = กลุ่ม GPU 1)
- `db` และ `nginx` ไม่เปิดพอร์ตออก host · พอร์ตเดียวที่เปิดคือ `3430` ของ `web`
- web ไม่เรียก upstream ตรง ทุกคำขอผ่าน NGINX เพื่อให้มี `X-Request-Id` ในล็อก (NFR-06)

## 2. ส่วนประกอบ

| ส่วน | เทคโนโลยี | หน้าที่ | ไฟล์หลัก (เจ้าของตาม CONTRACT §7) |
|---|---|---|---|
| หน้าเว็บ | Next.js 14 (pages router) · React 18 · CSS ล้วน | UI ภาษาไทย 5 หน้า + หน้า 403 · `data-testid` ตาม §10.4 · `build-stamp` ทุกหน้า | `hw/app/web/pages/**` · `components/**` |
| Web API + ตัวป้องกันหน้า | `server.mjs` (custom server ของ Next.js) | `/api/*` · session cookie HMAC · ตรวจสิทธิ์ก่อนส่งต่อให้ Next.js · migrate + seed ตอนเริ่ม | `hw/app/web/server.mjs` · `lib/api/*.mjs` · `lib/auth.mjs` |
| กติกา | ES module ฟังก์ชันล้วน ไม่มี dependency | R1–R4 · G1–G12 · `countAnswer` · `decideStatus` · `makeRules(overrides)` | `lib/rules.mjs` · `lib/active-rules.mjs` · `lib/bug-rules.mjs` |
| อ่านขนาดภาพ | parser ของ header JPEG (SOF0–SOF15) และ PNG (IHDR) | ความกว้าง/สูงจริงสำหรับ R4 · magic bytes สำหรับ G2 | `lib/image-meta.mjs` |
| Outbox | ตาราง `items` ใน PostgreSQL | คิวงานที่ทนการรีสตาร์ต · ไม่มีโบรกเกอร์ข้อความ | `db/schema.sql` · `lib/outbox.mjs` |
| Dispatcher | loop ใน process ของ web · N worker | หยิบตาม G4 · ส่งตาม §6 · ลองซ้ำตาม G5 · บันทึกผล | `lib/dispatcher.mjs` · `lib/ai-client.mjs` |
| NGINX | nginx 1.27 | `least_conn` + Passive Failover · ตรวจ Bearer · `log_format hw` · ใส่ `X-Request-Id` `X-Upstream` | `hw/app/nginx/**` · `hw/app/ai/serve/nginx/**` |
| mock-ai | Node 22 `node:http` ไม่มี dependency | ผลจากชื่อไฟล์ · `poison` · `fail2` · หน่วง `MOCK_DELAY_MS` | `hw/app/mock-ai/**` |
| serve (GPU) | FastAPI + Ultralytics YOLO11s · micro-batching | `POST /predict` ตอบ `raw` ตาม §6 | `hw/app/ai/serve/**` |
| eval · loadgen · failover | Python | `predictions.jsonl` · `loadgen_raw.jsonl` · `summary.json` · `failover_timeline.json` | `hw/app/ai/eval/**` · `hw/app/ai/loadgen/**` |
| train | Ultralytics `yolo11s.pt` fine-tune 3 คลาส | `results/train/*` | `hw/app/ai/train/**` |
| dashboard | หน้าเว็บบนเครื่องเรา 1280 × 720 | timelapse ช่วง `train` และ `eval` | `hw/app/dashboard/**` |

## 3. โครงข้อมูล (ER)

```mermaid
erDiagram
    USERS ||--o{ BATCHES : "ส่งชุด"
    BATCHES ||--|{ ITEMS : "มี 1-30 รายการ"
    ITEMS ||--|| ITEM_FILES : "เก็บไฟล์ภาพ"
    ITEMS ||--o{ ATTEMPTS : "ส่งไม่เกิน 3 ครั้ง"
    ITEMS ||--o{ OVERRIDES : "ถูกแก้ผล"
    USERS ||--o{ OVERRIDES : "เป็นผู้แก้"

    USERS {
        serial id PK
        text username UK
        text password_hash "scrypt"
        text role "staff reviewer admin"
        text unit "U1 U2 หรือ null"
        timestamptz created_at
    }
    BATCHES {
        bigserial id PK
        int user_id FK
        text unit
        boolean urgent "ด่วนทั้งชุด G3"
        int n_items "1 ถึง 30 G1"
        timestamptz created_at
    }
    ITEMS {
        bigserial id PK
        bigint batch_id FK
        text unit "data-unit"
        boolean urgent "data-urgent"
        text item_label "ชื่อไฟล์เดิม data-item"
        text mime
        int bytes "ไม่เกิน 5242880 G2"
        int width "อ่านจากไฟล์จริง R4"
        int height "อ่านจากไฟล์จริง R4"
        timestamptz received_at "ลำดับ G4 และวันของ G9"
        text status "QUEUED PROCESSING OK WARN ALERT INVALID ERROR"
        text original_status "สถานะที่กติกาตัดสิน G8"
        int seq UK "ลำดับการหยิบครั้งแรก data-seq"
        int attempts "0 ถึง 3 G5"
        text request_id "X-Request-Id ครั้งล่าสุด"
        text upstream "X-Upstream ครั้งล่าสุด"
        jsonb raw "คำตอบดิบของโมเดล"
        jsonb answer "car bus truck"
        text error
        timestamptz picked_at
        timestamptz finished_at
        timestamptz updated_at
    }
    ITEM_FILES {
        bigint item_id PK
        bytea data "ไบต์ของภาพ"
    }
    ATTEMPTS {
        bigserial id PK
        bigint item_id FK
        int attempt_no "1 ถึง 3"
        timestamptz t_send
        timestamptz t_recv
        int http_status "0 เมื่อเชื่อมต่อไม่ได้หรือ timeout"
        text request_id
        text x_upstream
        boolean ok
        text error
    }
    OVERRIDES {
        bigserial id PK
        bigint item_id FK
        text old_status
        text new_status
        text reason "อย่างน้อย 10 code point G8"
        int by_user_id FK
        timestamptz at
    }
    DISPATCHER_STATE {
        int id PK "มีแถวเดียว id เท่ากับ 1"
        boolean paused
        int urgent_streak "ด่วนติดกันล่าสุด G4"
        int last_seq "data-seq ล่าสุด"
        timestamptz updated_at
    }
```

- **Outbox** = แถว `items` ที่ `status = 'QUEUED'` · ดัชนี `items_outbox_idx ON items (urgent, received_at, id) WHERE status = 'QUEUED'` ทำให้การหยิบ "ด่วนก่อน · ตามเวลารับ" ใช้ดัชนีเดียว
- `items.status` = สถานะปัจจุบัน (หลังแก้ผล) · `items.original_status` = สถานะที่กติกาตัดสิน ตั้งครั้งเดียวและไม่เปลี่ยนเมื่อแก้ผล · ประวัติแก้ผลทุกครั้งอยู่ใน `overrides`
- `items.request_id` / `items.upstream` = ค่าของครั้งล่าสุด · ทุกครั้งอยู่ใน `attempts` (UNIQUE `item_id, attempt_no`)
- `dispatcher_state` มี 1 แถว เป็นจุดล็อกที่ทำให้การหยิบของหลาย worker เรียงกัน (§7.2)
- ชนิดคอลัมน์และ CHECK ครบอยู่ใน CONTRACT §4 · `schema.sql` เป็น idempotent

## 4. ลำดับการทำงานของ 1 ชุด (Sequence)

```mermaid
sequenceDiagram
    autonumber
    actor S as ผู้ส่งงาน
    participant W as web /api/batches
    participant DB as PostgreSQL Outbox
    participant D as Dispatcher worker
    participant N as NGINX :8080
    participant U as upstream 81xx หรือ 82xx

    S->>W: POST /api/batches files และ urgent
    W->>W: ตรวจ G12 แล้ว G1 แล้ว G3 แล้ว G2 และอ่านขนาดภาพจาก header
    alt ผิด G1 G2 หรือ G3
        W-->>S: 400 พร้อมรหัส error และข้อความไทยใน submit-error
    else ชุดปกติ
        W->>DB: BEGIN และ pg_advisory_xact_lock แล้วนับ P
        alt P + n เกิน 200
            W->>DB: ROLLBACK ไม่บันทึกรายการใด
            W-->>S: 429 และ Retry-After
        else P + n ไม่เกิน 200
            W->>DB: INSERT batches items item_files เป็น QUEUED แล้ว COMMIT
            W-->>S: 201 accepted n
        end
    else ชุดด่วน ไม่เกิน 5 รายการ
        W->>DB: INSERT เป็น QUEUED urgent true แล้ว COMMIT
        W-->>S: 201 accepted n
    end

    loop ทุก DISPATCH_POLL_MS ต่อ worker
        D->>DB: BEGIN และ SELECT dispatcher_state FOR UPDATE
        D->>D: g4Next จาก urgent_streak และงานที่รอ
        D->>DB: เลือกรายการ FOR UPDATE SKIP LOCKED แล้วตั้ง PROCESSING และ seq แล้ว COMMIT
        loop attempt 1 ถึง 3 จนกว่าจะสำเร็จ
            D->>DB: attempts เพิ่ม 1
            D->>N: POST /predict พร้อม Bearer และ X-Attempt
            N->>U: proxy_pass แบบ least_conn พร้อม X-Request-Id
            U-->>N: 200 พร้อม raw หรือ 500
            N-->>D: คำตอบพร้อม X-Request-Id และ X-Upstream
            D->>DB: INSERT attempts 1 แถว
        end
        alt สำเร็จ
            D->>D: answer จาก countAnswer แล้วสถานะจาก decideStatus
        else ไม่สำเร็จครบ 3 ครั้ง
            D->>D: สถานะ ERROR
        end
        D->>DB: UPDATE items ตั้ง status และ original_status เฉพาะแถวที่ยัง PROCESSING
    end

    S->>W: GET /api/items ทุก 1 วินาที
    W-->>S: รายการใหม่อยู่บน พร้อม data-seq data-attempts data-upstream
```

## 5. วงจรสถานะของรายการ (State)

```mermaid
stateDiagram-v2
    [*] --> QUEUED : ชุดผ่าน G1 G2 G3 G6 และบันทึกลง Outbox
    QUEUED --> PROCESSING : Dispatcher หยิบตาม G4 และให้ seq
    PROCESSING --> PROCESSING : ไม่สำเร็จ และ attempts น้อยกว่า 3 ลองซ้ำ G5
    PROCESSING --> OK : สำเร็จ และ G7 เลือก OK
    PROCESSING --> WARN : สำเร็จ และ G7 เลือก WARN
    PROCESSING --> ALERT : สำเร็จ และ G7 เลือก ALERT
    PROCESSING --> INVALID : สำเร็จ และ R4 ด้านสั้นน้อยกว่า 320
    PROCESSING --> ERROR : ไม่สำเร็จครบ 3 ครั้ง G5
    PROCESSING --> QUEUED : web รีสตาร์ต และ attempts น้อยกว่า 3

    state override_choice <<choice>>
    OK --> override_choice : ผู้ตรวจทานแก้ผล G8
    WARN --> override_choice : ผู้ตรวจทานแก้ผล G8
    ALERT --> override_choice : ผู้ตรวจทานแก้ผล G8
    INVALID --> override_choice : ผู้ตรวจทานแก้ผล G8
    ERROR --> override_choice : ผู้ตรวจทานแก้ผล G8
    override_choice --> OK
    override_choice --> WARN
    override_choice --> ALERT
    override_choice --> INVALID

    OK --> [*] : test reset
    ERROR --> [*] : test reset

    note right of ERROR
        ผู้ส่งงานส่งภาพนี้ใหม่เป็นชุดใหม่ได้
        original_status ไม่เปลี่ยนเมื่อแก้ผล
    end note
```

| จาก → ไป | เงื่อนไข | สิ่งที่บันทึก |
|---|---|---|
| (ใหม่) → `QUEUED` | ชุดผ่าน G12 G1 G3 G2 และ G6 (เฉพาะชุดปกติ) | `items` + `item_files` · `attempts = 0` · `seq = null` |
| `QUEUED` → `PROCESSING` | Dispatcher ทำงาน (`paused = false`) และ `g4Next` เลือกกลุ่มของรายการนี้ | `seq = last_seq + 1` (เฉพาะครั้งแรก) · `picked_at` |
| `PROCESSING` → `PROCESSING` | คำขอครั้งที่ k (k < 3) ไม่สำเร็จ | แถวใน `attempts` · รอ `RETRY_BACKOFF_MS` |
| `PROCESSING` → `OK` / `WARN` / `ALERT` / `INVALID` | ได้ 200 + `raw` ที่ถูกต้อง · `decideStatus(answer, width, height)` | `status = original_status` · `raw` `answer` `request_id` `upstream` `finished_at` |
| `PROCESSING` → `ERROR` | ครั้งที่ 3 ไม่สำเร็จ | `status = original_status = 'ERROR'` · `error` |
| `PROCESSING` → `QUEUED` | web เริ่มใหม่ขณะรายการค้าง และ `attempts < 3` | คง `seq` เดิม · ถ้า `attempts = 3` ปิดเป็น `ERROR` (`error = 'interrupted'`) |
| สถานะสุดท้าย → `OK` / `WARN` / `ALERT` / `INVALID` | ผู้ตรวจทาน · เหตุผล ≥ 10 code point (G8) | แถวใน `overrides` · `status` เปลี่ยน · `original_status` คงเดิม |
| ทุกสถานะ → (ลบ) | `POST /api/test/reset` | `TRUNCATE` ตารางรายการ · `last_seq = 0` · `urgent_streak = 0` · `paused = false` |

---

## 6. API contract ของ Dispatcher ↔ NGINX ↔ upstream

สัญญานี้ใช้ร่วมกันทั้ง Dispatcher ของเว็บ · `mock-ai-0/1` · `serve.py` บนเครื่องเช่า · สคริปต์วัดผล · `loadgen` (CONTRACT §3.2–3.5)

### 6.1 คำขอ

```http
POST /predict HTTP/1.1
Host: nginx:8080
Authorization: Bearer <AI_API_KEY>
X-Item-Id: 41
X-Attempt: 2
Content-Type: multipart/form-data; boundary=----hw

------hw
Content-Disposition: form-data; name="file"; filename="c12_b1_t3_a.jpg"
Content-Type: image/jpeg

<ไบต์ของภาพ>
------hw--
```

| ส่วน | ข้อกำหนด |
|---|---|
| ปลายทาง | `AI_BASE_URL` + `/predict` · โหมดจำลอง `http://nginx:8080` · โหมด GPU `http://host.docker.internal:18080` (SSH tunnel ไปพอร์ต 8080 ของเครื่องเช่า) · **ห้ามเรียก upstream ตรง** |
| เนื้อหา | `multipart/form-data` · part ชื่อ `file` 1 ภาพต่อคำขอ · `filename` = ชื่อไฟล์เดิมที่ผู้ใช้อัปโหลด (mock อ่านชื่อนี้) |
| `Authorization` | `Bearer <AI_API_KEY>` ทุกคำขอ · NGINX ตรวจก่อน proxy (`map $http_authorization`) และ upstream ตรวจซ้ำเมื่อมี env `AI_API_KEY` |
| `X-Attempt` | ครั้งที่ของ Dispatcher 1–3 · mock ใช้ตัดสิน `fail2` (ครั้งที่ 1–2 → 500) เพราะครั้งต่าง ๆ อาจไปคนละ mock |
| `X-Item-Id` | `items.id` (ไม่บังคับ ใช้ debug) |
| timeout | ฝั่งผู้เรียก 60 วินาทีต่อครั้ง (`AI_TIMEOUT_MS=60000`) · NGINX `proxy_connect_timeout 2s` · `proxy_read_timeout 65s` |

### 6.2 คำตอบ

คำตอบ 200 (upstream ส่ง body · NGINX เพิ่ม header):

```http
HTTP/1.1 200 OK
Content-Type: application/json
X-Request-Id: 5b1e0c7a9d2f4e6b8a1c3d5e7f901234
X-Upstream: 127.0.0.1:8201

{"tag": "hw-12a-xxxxxx", "model": "mock",
 "raw": {"boxes": [{"cls": "car", "conf": 0.9134, "xyxy": [12, 40, 118, 96]},
                   {"cls": "car", "conf": 0.1200, "xyxy": [0, 0, 10, 10]}],
         "conf_threshold": 0.25, "imgsz": 640}}
```

| ช่อง / header | ข้อกำหนด |
|---|---|
| `raw.boxes[]` | ทุกกรอบที่ `conf` ≥ 0.10 · `cls` ∈ `car` `bus` `truck` · `conf` ทศนิยม 4 ตำแหน่ง · `xyxy` พิกเซลของภาพต้นฉบับ |
| `raw.conf_threshold` | ค่าเดียวที่ใช้ตลอด (0.10–0.90) · upstream **ไม่** ตัดกรอบด้วยค่านี้ ผู้เรียกนับเอง (§8.1) |
| `raw.imgsz` | ขนาดภาพที่โมเดลใช้ |
| `tag` · `model` | ป้ายเครื่อง · `mock` / `baseline` / `trained` (ไม่บังคับ) |
| `X-Request-Id` | `$request_id` ของ NGINX 32 ตัวฐาน 16 · NGINX ส่งค่าเดียวกันไป upstream ด้วย · ผู้เรียกเก็บ **ตามที่ได้รับ** ไม่สร้างเอง |
| `X-Upstream` | `$upstream_addr` · เมื่อ NGINX ลองตัวถัดไปจะเป็น `127.0.0.1:8201, 127.0.0.1:8101` (ตัวสุดท้ายคือผู้ตอบ) · เก็บตามที่ได้รับ |

### 6.3 รหัสสถานะและการตีความของ Dispatcher

| คำตอบ | เกิดเมื่อ | Dispatcher |
|---|---|---|
| 200 + JSON ที่มี `raw.boxes` (array) และ `raw.conf_threshold` (number) | สำเร็จ | สำเร็จ → `countAnswer` → `decideStatus` |
| 200 แต่ JSON เสีย หรือไม่มี `raw` | คำตอบเสีย | ไม่สำเร็จ (`bad_response`) |
| 400 `{"error":"no_file"}` | ไม่มี part `file` | ไม่สำเร็จ |
| 401 `{"error":"unauthorized"}` | Bearer ไม่ตรง | ไม่สำเร็จ |
| 413 | body เกิน `client_max_body_size 32m` | ไม่สำเร็จ |
| 500 `{"error":"mock_failure"}` | mock: `poison` ทุกครั้ง · `fail2` ครั้งที่ 1–2 | ไม่สำเร็จ |
| 502 / 504 | NGINX ไม่มี upstream ที่ตอบได้ / หมดเวลา | ไม่สำเร็จ |
| 503 `{"error":"not_ready"}` | upstream ยังโหลดโมเดลไม่เสร็จ | ไม่สำเร็จ |
| ไม่มีคำตอบ (`status = 0`) | เชื่อมต่อไม่ได้ หรือเกิน 60 วินาที | ไม่สำเร็จ (`timeout` / `connect: …`) |

"ไม่สำเร็จ" ทุกแบบนับเป็น 1 ครั้งของ G5 (§7.3)

### 6.4 ฝั่ง NGINX

```nginx
log_format hw '$request_id|$msec|$upstream_addr|$upstream_response_time|$request_time|$status|$request_method|$uri|hw-12a-xxxxxx';
map $http_authorization $hw_auth_ok { default 0; "Bearer <AI_API_KEY>" 1; }   # โหมด GPU: อยู่ในไฟล์ include ที่ไม่ commit
upstream hw_ai {
    least_conn;
    server 127.0.0.1:8101 max_fails=1 fail_timeout=10s;
    server 127.0.0.1:8201 max_fails=1 fail_timeout=10s;
}
server {
    listen 8080;
    client_max_body_size 32m;
    access_log /var/log/hw/nginx_access.log hw;
    error_log  /var/log/hw/nginx_error.log warn;
    add_header X-Request-Id $request_id always;
    add_header X-Upstream   $upstream_addr always;
    location / {
        if ($hw_auth_ok = 0) { return 401 '{"error":"unauthorized"}'; }
        proxy_pass http://hw_ai;
        proxy_set_header X-Request-Id $request_id;
        proxy_next_upstream error timeout non_idempotent;
        proxy_connect_timeout 2s;
        proxy_read_timeout 65s;
    }
}
```

- **Failover แบบ passive:** upstream ที่เชื่อมต่อไม่ได้ (เช่น `docker compose stop mock-ai-1` หรือหยุด process กลุ่ม GPU 1) → NGINX ส่งคำขอเดียวกันไปตัวถัดไปทันที (`proxy_next_upstream error timeout non_idempotent` ต้องมี `non_idempotent` เพราะเป็น POST) แล้วพักตัวที่ล้ม `fail_timeout` วินาที · ผู้เรียกเห็นคำตอบ 200 ตามปกติ
- **HTTP 500 จาก upstream ไม่ถูก NGINX ลองซ้ำ** (ไม่มี `http_500` ใน `proxy_next_upstream`) → การลองซ้ำของ `poison` / `fail2` เป็นของ Dispatcher (G5) เท่านั้น จำนวน `data-attempts` จึงตรงกับที่ G5 กำหนด
- ช่องสุดท้ายของ `log_format hw` เป็นป้ายเครื่องตายตัว (โหมดจำลองแทนค่าจาก `STUDENT_TAG` ตอนเริ่ม container) · ล็อกเขียนที่ `hw/app/logs/` (mount ออกนอก container)
- ไฟล์ conf ที่ commit ไม่มี key จริง (`include` ไฟล์ key ที่ไม่ commit หรือ `<AI_API_KEY>`)

### 6.5 สิ่งที่ผู้เรียกบันทึก

| ผู้เรียก | ที่บันทึก | ค่า |
|---|---|---|
| Dispatcher | `attempts` 1 แถวต่อครั้ง · `items` ค่าครั้งล่าสุด | `t_send` `t_recv` `http_status` `request_id` `x_upstream` `ok` `error` |
| สคริปต์วัดผล | `predictions.jsonl` · `baseline_predictions.jsonl` · `val_predictions.jsonl` | ตาม schema ของ predictions (CONTRACT §6.1) |
| `loadgen` | `loadgen_raw.jsonl` | ตาม CONTRACT §6.2 |
| หน้า `/telemetry` | คำนวณจาก `attempts` | `attemptUpstreamOutcomes(x_upstream, http_status)` → ทุกที่อยู่ก่อนตัวสุดท้ายนับว่าล้ม · ตัวสุดท้าย ok เมื่อ 200 |

---

## 7. การออกแบบ Outbox และ Dispatcher (G3 · G4 · G5 · G6)

### 7.1 Outbox และการรับชุด

1. `POST /api/batches` อ่าน multipart ทั้งหมด (ไม่เกิน 30 + 1 ไฟล์ ขนาดละไม่เกิน 5 MB + 1 ไบต์ ก่อนหยุดอ่าน) แล้วตรวจตามลำดับ **G12 → G1 → G3 → G2 → G6** หยุดที่ข้อแรกที่ผิด (CONTRACT D6)
2. ผ่านทุกข้อ → `INSERT batches` + `items` (`QUEUED`) + `item_files` ใน **ธุรกรรมเดียว** แล้ว `COMMIT` → ตอบ 201 · ผิดข้อใด → ไม่ INSERT อะไรเลย (ทั้งชุดหรือไม่มีเลย)
3. Outbox คือแถว `items` ที่ `QUEUED` · Dispatcher ใน process เดียวกันอ่านจากตารางนี้ ไม่มี in-memory queue ที่หายเมื่อรีสตาร์ต
4. ตอนเริ่ม web: `PROCESSING` ที่ `attempts < 3` → `QUEUED` (คง `seq`) · `PROCESSING` ที่ `attempts = 3` → `ERROR`

### 7.2 G3 · งานด่วน

| เรื่อง | วิธีทำ |
|---|---|
| รับค่า | checkbox `submit-urgent` → field `urgent` (`true` `1` `on` = ด่วน) · ด่วนเป็นคุณสมบัติของ **ทั้งชุด** เก็บใน `batches.urgent` และคัดลอกลง `items.urgent` ทุกแถว |
| ตรวจ | `g3Urgent(n, urgent)`: `urgent` และ n > 5 → 400 `G3_URGENT_LIMIT` "ชุดด่วนส่งได้ไม่เกิน 5 ภาพ" · ปฏิเสธทั้งชุด ไม่บันทึกรายการใด |
| ค่าขอบ | 5 → รับ · 6 → ปฏิเสธ (ชุดปกติ 6 → รับ) |
| ผลต่อส่วนอื่น | ชุดด่วนข้าม G6 (§7.5) · Dispatcher หยิบก่อนตาม G4 · แถวแสดง `data-urgent="true"` |

### 7.3 G4 · ลำดับการหยิบ 4 : 1

**สถานะที่ใช้:** แถวเดียวใน `dispatcher_state` (`paused` · `urgent_streak` · `last_seq`)

**การหยิบ 1 รายการ (1 ธุรกรรม · ทุก worker ใช้ขั้นตอนเดียวกัน):**

```sql
BEGIN;
SELECT paused, urgent_streak, last_seq FROM dispatcher_state WHERE id = 1 FOR UPDATE;   -- ล็อก: การหยิบเรียงกันทีละครั้ง
-- ถ้า paused → ROLLBACK แล้วรอ DISPATCH_POLL_MS
SELECT EXISTS (SELECT 1 FROM items WHERE status = 'QUEUED' AND urgent)     AS urgent_waiting,
       EXISTS (SELECT 1 FROM items WHERE status = 'QUEUED' AND NOT urgent) AS normal_waiting;
-- g4Next(urgent_waiting, normal_waiting, urgent_streak) → {pick, urgent_streak}
SELECT id FROM items WHERE status = 'QUEUED' AND urgent = $pick
 ORDER BY received_at, id LIMIT 1 FOR UPDATE SKIP LOCKED;
UPDATE items SET status = 'PROCESSING', seq = COALESCE(seq, $last_seq + 1),
                 picked_at = COALESCE(picked_at, now()) WHERE id = $id;
UPDATE dispatcher_state SET urgent_streak = $new_streak, last_seq = $new_last_seq WHERE id = 1;
COMMIT;
```

**`g4Next(urgent_waiting, normal_waiting, urgent_streak)`**

| มีด่วนรอ | มีปกติรอ | `urgent_streak` | หยิบ | `urgent_streak` ใหม่ |
|---|---|---|---|---|
| ใช่ | ไม่ | ใดก็ได้ | ด่วน | +1 |
| ใช่ | ใช่ | < 4 | ด่วน | +1 |
| ใช่ | ใช่ | ≥ 4 | **ปกติ** | 0 |
| ไม่ | ใช่ | ใดก็ได้ | ปกติ | 0 |
| ไม่ | ไม่ | ใดก็ได้ | ไม่หยิบ | เดิม |

- ในกลุ่มเดียวกันเรียง `received_at, id` (เวลารับ · `id` แยกรายการในชุดเดียวกันตามลำดับไฟล์)
- `seq` ได้ **ครั้งเดียว** ตอนหยิบครั้งแรก (`COALESCE`) · การลองซ้ำของ G5 ไม่หยิบใหม่ จึงไม่ทำให้ `data-seq` เพี้ยน
- ล็อก `FOR UPDATE` ของแถว state ทำให้ 4 worker หยิบเรียงกันตามกติกาเสมอ แม้ส่งพร้อมกัน · `SKIP LOCKED` กันแถวที่ worker อื่นถือ
- ตัวอย่าง (V9): หยุด Dispatcher → ส่งปกติ N1–N10 แล้วด่วน U1–U5 และ U6–U10 → เปิด → ลำดับ `data-seq` = U1 U2 U3 U4 **N1** U5 U6 U7 U8 **N2** U9 U10 N3 … N10 · ไม่มีด่วนติดกันเกิน 4 ขณะมีปกติรอ และด่วนทุกรายการถูกหยิบก่อน N3
- หยุด/เปิด: `POST /api/test/dispatcher {"paused": true|false}` เขียน `dispatcher_state.paused` · worker ตรวจทุกครั้งก่อนหยิบ (รายการที่กำลังส่งอยู่ทำต่อจนจบ)

### 7.4 G5 · ลองซ้ำไม่เกิน 3 ครั้ง

```text
attempt = 0
loop:
    attempt = UPDATE items SET attempts = attempts + 1 WHERE id = $id AND status = 'PROCESSING' RETURNING attempts
    res = POST /predict (X-Attempt: attempt, timeout 60 s)          -- §6
    INSERT attempts(item_id, attempt_no = attempt, t_send, t_recv, http_status, request_id, x_upstream, ok, error)
    switch g5AfterAttempt(attempt, ok = res.status == 200 && raw ถูกต้อง):
        "SUCCESS": status = decideStatus(countAnswer(raw), width, height); break
        "RETRY":   sleep RETRY_BACKOFF_MS; continue                    -- attempt < 3 · worker เดิม ไม่คืนเข้าคิว
        "ERROR":   status = 'ERROR'; break                             -- attempt = 3 · ไม่มีครั้งที่ 4
UPDATE items SET status = $s, original_status = $s, raw, answer, request_id, upstream, error, finished_at = now()
 WHERE id = $id AND status = 'PROCESSING'
```

| เรื่อง | วิธีทำ |
|---|---|
| นิยามไม่สำเร็จ | HTTP ≠ 200 · ไม่ได้คำตอบใน 60 วินาที (`AbortController`) · เชื่อมต่อไม่ได้ · คำตอบ 200 ที่ไม่มี `raw` ถูกต้อง |
| เพดาน | `attempts` มี CHECK 0–3 ใน DB · `g5AfterAttempt` คืน `ERROR` ที่ครั้งที่ 3 · `data-attempts` ≤ 3 เสมอ |
| ค่าขอบ | `fail2` (ล้ม 2 ครั้ง ครั้งที่ 3 สำเร็จ) → ผลตามชื่อไฟล์ `data-attempts="3"` · `poison` (ล้ม 3 ครั้ง) → `ERROR` `data-attempts="3"` |
| ไม่กระทบรายการอื่น | แต่ละรายการลองซ้ำใน worker ของตัวเอง · worker อื่นหยิบรายการถัดไปต่อ · รายการอื่นในชุดได้ผลครบ |
| ส่งใหม่ | รายการ `ERROR` ไม่ถูกส่งเองอีก · ผู้ส่งงานส่งภาพนั้นเป็นชุดใหม่ได้ |
| Failover ไม่กินโควตา | การสลับ upstream ของ NGINX เมื่อเชื่อมต่อไม่ได้เกิดภายในคำขอเดียว จึงนับเป็น 1 ครั้ง และมักสำเร็จ (§6.4) |

### 7.5 G6 · เพดาน 429

```sql
BEGIN;
SELECT pg_advisory_xact_lock(4206);                -- ชุดปกติที่ส่งพร้อมกันตรวจทีละชุด
SELECT count(*) AS p FROM items WHERE NOT urgent AND status IN ('QUEUED', 'PROCESSING');
-- g6Check(p, n, urgent=false) → ok: INSERT … COMMIT → 201 · ไม่ ok: ROLLBACK → 429
```

| เรื่อง | วิธีทำ |
|---|---|
| P | จำนวนรายการ **ปกติ** ที่ `QUEUED` + `PROCESSING` ทั้งระบบ (ทุกเขต) · SQL เดียวกับ `telemetry-pending` |
| เงื่อนไข | ชุดปกติขนาด n รับเมื่อ P + n ≤ 200 · เกิน → HTTP 429 `G6_CAPACITY` + header `Retry-After` และ body `retry_after` · ไม่บันทึกรายการใด |
| `Retry-After` | max(60, ⌈(P + n − 200) ÷ 8⌉ × 60) วินาที · คิดด้วยจำนวนเต็ม |
| ชุดด่วน | ไม่ล็อก ไม่นับ ไม่ถูกปฏิเสธด้วย G6 (ยังต้องผ่าน G1 G2 G3) · รายการด่วนไม่ถูกนับเข้า P |
| ความถูกต้องเมื่อส่งพร้อมกัน | advisory lock ทำให้นับ P และ INSERT เป็นขั้นเดียว 2 ชุดที่ส่งพร้อมกันไม่ผ่านด้วย P เดียวกัน |
| ค่าขอบ | P + n = 199 → รับ · 200 → รับ · 201 → 429 `Retry-After: 60` · 209 → 429 `Retry-After: 120` |
| ทดสอบ (V11) | หยุด Dispatcher → ส่งชุดปกติจนค้าง 200 (รับ) → ชุดปกติ 1 รายการ = 201 → 429 + `Retry-After: 60` → ชุดด่วนยังรับ |
| หน้าเว็บ | `submit-error` แสดง "คิวงานปกติเต็ม กรุณาส่งใหม่ในอีก 60 วินาที" |

### 7.6 การทำงานพร้อมกันและการ reset

- `DISPATCH_CONCURRENCY = 4` worker · ส่งพร้อมกันได้ 4 คำขอ (`MOCK_DELAY_MS = 200` → ชุด 30 รายการเสร็จราว 30 ÷ 4 × 0.2 ≈ 1.5–2 วินาที ต่ำกว่าเพดาน 60 วินาทีมาก)
- ทุกการเขียนผลใช้ `WHERE id = $1 AND status = 'PROCESSING'` → คำตอบที่มาถึงหลัง `reset` ไม่ไปทับรายการใหม่
- `reset` ใช้ `TRUNCATE` ไม่ `RESTART IDENTITY` (id ใหม่ไม่ชนกับคำขอที่ค้าง) แล้วตั้ง `paused = false` `urgent_streak = 0` `last_seq = 0`

---

## 8. การนับ `answer` และการตัดสินสถานะ

### 8.1 `countAnswer(raw)`

นับกรอบใน `raw.boxes` ที่ `cls` ∈ {`car`,`bus`,`truck`} และ `round(conf × 10000) ≥ round(conf_threshold × 10000)` → `{car, bus, truck}` · ใช้ฟังก์ชันเดียวกันทั้ง Dispatcher สคริปต์วัดผล และ selfcheck (CONTRACT §8.4)

### 8.2 `decideStatus(answer, width, height)` = `g7Pick([r1, r2, r3, r4])`

| กติกา | ฟังก์ชัน | เงื่อนไข (จำนวนเต็มล้วน) | ให้ |
|---|---|---|---|
| R1 | `r1(answer)` | T ≤ 15 / 16 ≤ T ≤ 30 / T ≥ 31 | `OK` / `WARN` / `ALERT` |
| R2 | `r2(answer)` | T ≥ 1 และ H × 100 > 40 × T | `WARN` (ไม่เข้า → `null`) |
| R3 | `r3(answer)` | `truck` ≥ 8 | `ALERT` (ไม่เข้า → `null`) |
| R4 | `r4(width, height)` | min(width, height) < 320 หรืออ่านขนาดไม่ได้ | `INVALID` (ไม่เข้า → `null`) |
| G7 | `g7Pick(list)` | เลือกตัวที่สำคัญที่สุด ข้าม `null` | `INVALID` > `ALERT` > `WARN` > `OK` |

- `width` `height` อ่านจาก header ของไฟล์ที่อัปโหลด **ตอนรับชุด** (ไม่เชื่อชื่อไฟล์ ไม่เชื่อ `raw.imgsz`) → R4 ทำงานเหมือนกันทั้งโหมดจำลองและโหมด GPU
- ภาพที่เข้า R4 ยังถูกส่งไปโมเดลตามปกติ (ทุกรายการใช้เส้นทางเดียว) แล้ว G7 ให้ `INVALID` ชนะ เช่น 640 × 319 ชื่อ `c2_b0_t8` → `INVALID`
- ตัวชี้วัด `status_agreement` ใช้ `statusFromCounts(answer)` = `g7Pick([r1, r2, r3])` (ไม่ใช้ R4)
- `BUG_MODE=1`: `active-rules.mjs` สร้างชุดกติกาด้วย `makeRules(BUG_OVERRIDES)` · `decideStatus` เรียก `r1`–`r4` ผ่าน object นั้น · รายละเอียดของบั๊กอยู่ในไฟล์แยกที่ผู้ทดสอบไม่เปิดก่อนรัน BUG-HUNT

---

## 9. สิทธิ์ (G12) · รายงาน (G9–G11) · หน้าสถานะระบบ

### 9.1 ตารางสิทธิ์

| การกระทำ | ผู้ส่งงาน (`staff`) | ผู้ตรวจทาน (`reviewer`) | ผู้ดูแลระบบ (`admin`) |
|---|---|---|---|
| ส่งชุด `/submit` · `POST /api/batches` | ✓ (เขตตัวเอง) | ✗ 403 | ✗ 403 |
| ดูผล `/results` · `GET /api/items` | ✓ เฉพาะเขตตัวเอง | ✓ ทุกเขต | ✗ 403 |
| แก้ผล `override-open` · `POST /api/items/:id/override` | ✗ (ไม่มีปุ่มใน DOM · API 403) | ✓ | ✗ 403 |
| รายงาน `/report` · `GET /api/report` · CSV | ✗ 403 | ✓ | ✗ 403 |
| สถานะระบบ `/telemetry` · `GET /api/telemetry` | ✗ 403 | ✗ 403 | ✓ |

- ไม่ได้ล็อกอิน → 302 ไป `/login` (API → 401) · ล็อกอินแล้วแต่ไม่มีสิทธิ์ → หน้า 403 ภาษาไทย (API → 403) · ตรวจที่ `server.mjs` ก่อนส่งต่อให้ Next.js และตรวจซ้ำในทุก API
- การกรองตามเขตทำใน SQL (`WHERE unit = $user_unit`) ไม่ใช่ซ่อนในหน้าเว็บ
- session = cookie `rc_session` (payload + HMAC-SHA256 ด้วย `SESSION_SECRET`) `HttpOnly` `SameSite=Lax` · รหัสผ่านเก็บเป็น scrypt hash

### 9.2 G8 · การแก้ผล

`BEGIN` → `SELECT … FOR UPDATE` → ต้องเป็นสถานะสุดท้าย (`NOT_FINAL` ถ้าไม่ใช่) → `g8Reason(reason, role)` (บทบาท `reviewer` และ code point หลัง trim ≥ 10) → `INSERT overrides(old_status, new_status, reason, by_user_id, at)` → `UPDATE items SET status = new` (`original_status` ไม่เปลี่ยน) → `COMMIT` · ปฏิเสธ → `override-error` และไม่บันทึกอะไร

### 9.3 G9 · G10 · G11 · รายงานรายวัน

- แถวของวัน D เขต U = รายการที่ `bangkokDate(received_at) = D` และ `unit = U` ที่มีสถานะสุดท้ายแล้ว · ใช้ `status` หลังแก้ผล
- `total` = OK + WARN + ALERT + INVALID + ERROR · อัตราปกติ `g9OkRate(ok, warn, alert)`: ตัวหาร D = ok + warn + alert · D = 0 → `NA` · `x10 = floor((ok × 2000 + D) ÷ (2 × D))` (ปัดครึ่งขึ้นด้วยจำนวนเต็ม) · แสดง `x10 ÷ 10` ทศนิยม 1 ตำแหน่ง
- G10: `x10 < 700` → `data-alert="red"` (แถวพื้นแดง) · อื่น ๆ และ `NA` → `none`
- แสดง 2 แถวเสมอ (`U1` แล้ว `U2`) แม้ไม่มีรายการ
- G11: `GET /api/report.csv?date=YYYY-MM-DD` → header `date,unit,total,ok,warn,alert,invalid,error,ok_rate` + 1 บรรทัดต่อเขต · ค่ามาจากฟังก์ชันเดียวกับ `report-row` จึงตรงกันเสมอ

### 9.4 หน้าสถานะระบบ

- `telemetry-pending` = P (SQL เดียวกับ G6) · `upstream-row` 1 แถวต่อที่อยู่ใน `AI_UPSTREAMS` (+ ที่อยู่อื่นที่เคยเห็นใน `X-Upstream`)
- `data-count` = จำนวนคำตอบ 200 ที่ upstream นั้นเป็นผู้ตอบ (ตัวสุดท้ายใน `X-Upstream`) ตั้งแต่ reset
- `data-state` = `down` เมื่อคำขอล่าสุดที่ไป upstream นี้ล้มเหลว หรือไม่มีคำตอบสำเร็จจาก upstream นี้ใน 30 วินาทีล่าสุดขณะที่ upstream อื่นมี · ไม่เช่นนั้น `up`

---

## 10. ข้อกำหนดของเว็บเพื่อการตรวจ

ชุดทดสอบ Playwright ของผู้สอน (ค่าทดสอบไม่เปิดเผย) รันใน GitHub Actions กับเว็บโหมดจำลอง · เว็บต้องทำตามข้อกำหนดนี้ทุกข้อ · ข้อความแต่ละส่วนคัดจากโจทย์กลาง แล้วตามด้วย "การออกแบบที่รองรับ" ของระบบนี้

### 10.1 · การเปิดระบบ

```bash
cd hw/app
cp .env.example .env
docker compose up -d --build
```

- หลังคำสั่งที่ 3 จบ `GET http://127.0.0.1:3430/api/health` ต้องตอบ 200 พร้อม `{"status":"ok"}` ภายใน **600 วินาที** โดยไม่ต้องแก้ไฟล์ใด
- ค่าใน `.env.example` เป็นโหมดจำลอง: `AI_MODE=mock` · `ENABLE_TEST_API=1` · `TEST_KEY=hw-test-key` · `BUG_MODE=0` · `MOCK_DELAY_MS=200` · `STUDENT_TAG=<ป้ายเครื่องของข้อนี้>` (repo นี้ใช้ `hw-12a-xxxxxx` จนถึงวัน T0)
- service ใน `docker-compose.yml` ต้องใช้ชื่อ: `web` · `db` · `nginx` · `mock-ai-0` · `mock-ai-1`
- NGINX ของโหมดจำลองใช้ `least_conn` + Failover และรูปแบบล็อก NGINX (`log_format hw`) เขียนล็อกที่ `hw/app/logs/nginx_access.log` (mount ออกมานอก container)
- ชุดขนาด 30 รายการต้องได้สถานะสุดท้ายครบภายใน 60 วินาที

**การออกแบบที่รองรับ:** `web` `depends_on` `db` (healthcheck `pg_isready`) · web รัน `schema.sql` (idempotent) + seed บัญชีตอนเริ่ม แล้ว `/api/health` จึงตอบ `{"status":"ok"}` (ก่อนพร้อมตอบ 503) · compose อ่านค่าแบบ `${KEY:-ค่าเริ่ม}` จึงเปิดได้ทั้งจาก `.env` และ `BUG_MODE=1 docker compose up -d` · `nginx` mount `./logs:/var/log/hw` · ชุด 30 รายการใช้ 4 worker × 200 ms (§7.6)

### 10.2 · บัญชีทดสอบ

รหัสผ่านของทุกบัญชีคือ `Hw-test-pass` (ใช้ได้เฉพาะโหมดจำลอง)

| ชื่อผู้ใช้ | บทบาท | หน่วยงาน |
|---|---|---|
| `staff1` | ผู้ส่งงาน | `U1` |
| `staff2` | ผู้ส่งงาน | `U2` |
| `reviewer1` | ผู้ตรวจทาน | ทุกหน่วยงาน |
| `admin1` | ผู้ดูแลระบบ | — |

**การออกแบบที่รองรับ:** seed แบบ idempotent ตอนเริ่ม web ด้วยรหัสผ่านจาก `SEED_PASSWORD` (ค่าใน `.env.example` = `Hw-test-pass`) · โหมด GPU ตั้งค่าของตัวเองใน `.env` ที่ไม่ commit · หน้าแรกหลังล็อกอิน: `staff` → `/submit` · `reviewer` → `/results` · `admin` → `/telemetry` · `/api/test/reset` ไม่ลบบัญชีและไม่ล้าง session

### 10.3 · ตัวประมวลผลจำลองและ API สำหรับทดสอบ

- `mock-ai-0` และ `mock-ai-1` ใช้ API contract เดียวกับฝั่ง GPU (§6) · ผลของโมเดลมาจาก **ชื่อไฟล์** ตามหัวข้อ "รูปแบบจำลอง" ในไฟล์โจทย์: `c<car>_b<bus>_t<truck>` เช่น `c12_b1_t3.jpg` = รถยนต์ 12 · รถบัส 1 · รถบรรทุก 3 · ชื่อไฟล์แบบอื่น = `c5_b0_t0` · ใช้เวลา `MOCK_DELAY_MS` มิลลิวินาทีต่อรายการ
- ชื่อไฟล์มีข้อความต่อท้ายรูปแบบได้ เช่น `_a` ก่อนนามสกุลไฟล์ (`c12_b1_t3_a.jpg`)
- รายการที่ชื่อไฟล์มีคำว่า `poison` → mock ตอบ HTTP 500 ทุกครั้ง · มีคำว่า `fail2` → mock ตอบ HTTP 500 ใน 2 ครั้งแรกของรายการนั้น แล้วตอบปกติในครั้งที่ 3 (ใช้ทดสอบ G5)
- API ทดสอบ (เปิดเมื่อ `ENABLE_TEST_API=1` · ต้องมี header `X-Test-Key: hw-test-key`)

| API | ผล |
|---|---|
| `POST /api/test/reset` | ล้างรายการ ผล และรายงานทั้งหมด คงบัญชีผู้ใช้ · ตั้ง Dispatcher เป็นทำงาน · ตั้งเลข `data-seq` กลับเป็น 0 |
| `POST /api/test/dispatcher` body `{"paused": true}` หรือ `{"paused": false}` | หยุดหรือเปิด Dispatcher (ใช้ทดสอบ G4 และ G6: หยุด → ส่งชุด → เปิด) |

**การออกแบบที่รองรับ:** mock แยกชื่อไฟล์ด้วย regex `c(\d{1,3})_b(\d{1,3})_t(\d{1,3})` (ไม่สนตัวพิมพ์ · ครั้งแรกที่พบ) · `fail2` ตัดสินจาก header `X-Attempt` ที่ Dispatcher ส่ง (ครั้งที่ 1–3 อาจไปคนละ mock) · mock สร้างกรอบตามจำนวน + กรอบหลอก `conf 0.1200` ที่ต่ำกว่า `conf_threshold` เพื่อทดสอบ `countAnswer` · mock ไม่ตัดสินสถานะและไม่ดู R4 · `ENABLE_TEST_API` ≠ `1` → `/api/test/*` ตอบ 404 · key ผิด → 403 · `reset` = `TRUNCATE` + ตั้ง `dispatcher_state` ใหม่ (§7.6)

### 10.4 · หน้าเว็บและ data-testid

| หน้า | เส้นทาง | `data-testid` ที่ต้องมี |
|---|---|---|
| เข้าสู่ระบบ | `/login` | `login-username` · `login-password` · `login-submit` · `login-error` |
| ส่งงาน | `/submit` | `submit-files` (input type=file เลือกหลายไฟล์) · `submit-urgent` (checkbox) · `submit-send` · `submit-error` · (ข้อนี้ input เป็นภาพ จึงใช้ `submit-files` ไม่ใช้ `submit-text`) |
| ผล | `/results` | `result-row` (1 แถวต่อ 1 รายการ) · ในแถวมีปุ่ม `override-open` (เห็นเฉพาะผู้มีสิทธิ์) |
| แก้ผล | กล่องโต้ตอบ | `override-status` (select) · `override-reason` · `override-submit` · `override-error` |
| รายงานรายวัน | `/report` | `report-date` (input type=date) · `report-row` (1 แถวต่อ 1 หน่วยงาน) · `report-export-csv` |
| สถานะระบบ | `/telemetry` | `telemetry-pending` (จำนวนรายการปกติที่ `QUEUED` + `PROCESSING`) · `upstream-row` (1 แถวต่อ 1 upstream) |
| ทุกหน้า | — | `build-stamp` ท้ายหน้า แสดง `STUDENT_TAG` · `AI_MODE` · รหัส commit แบบสั้น · เวลา UTC ของเซิร์ฟเวอร์ (โหมด GPU แสดง instance id ของ Vast.ai ด้วย) |

| องค์ประกอบ | แอตทริบิวต์ที่ต้องมี |
|---|---|
| `result-row` | `data-item` (ชื่อไฟล์) · `data-unit` · `data-urgent` (`true`/`false`) · `data-status` · `data-original-status` · `data-seq` (เลขลำดับที่ Dispatcher หยิบครั้งแรก เริ่มที่ 1 เพิ่มทีละ 1 ทั้งระบบ · ว่างเมื่อยังไม่ถูกหยิบ) · `data-attempts` (0–3) · `data-upstream` · `data-request-id` |
| `report-row` | `data-unit` · `data-ok-rate` (เช่น `90.0` หรือ `NA`) · `data-alert` (`red`/`none`) · `data-total` · `data-n-ok` · `data-n-warn` · `data-n-alert` · `data-n-invalid` · `data-n-error` |
| `upstream-row` | `data-upstream` (ค่าเดียวกับ `X-Upstream`) · `data-state` (`up` หรือ `down`: `down` เมื่อคำขอล่าสุดที่ส่งไป upstream นี้ล้มเหลว หรือไม่มีคำตอบจาก upstream นี้ใน 30 วินาทีล่าสุดขณะที่ upstream อื่นมี) · `data-count` (จำนวนคำตอบที่ได้จาก upstream นี้ตั้งแต่ reset) |

- หน้า `/results` แสดงทุกรายการที่ผู้ใช้มีสิทธิ์เห็นในหน้าเดียว **ไม่แบ่งหน้า** (อย่างน้อย 300 แถว) รายการใหม่อยู่บน
- หน้า `/report` เปิดมาเป็นวันนี้ตามเวลา Asia/Bangkok · `total` คือจำนวนรายการที่ได้สถานะสุดท้ายแล้ว (`OK` + `WARN` + `ALERT` + `INVALID` + `ERROR`)
- คำขอที่ถูกปฏิเสธต้องแสดงข้อความใน `submit-error` หรือ `override-error` และ **ไม่บันทึกรายการใดในชุดนั้น** · การปฏิเสธตาม G6 ต้องตอบ HTTP 429 พร้อม `Retry-After` ที่ API ส่งชุด
- ผู้ใช้ที่ไม่มีสิทธิ์เข้าหน้าใด ต้องถูกพากลับ `/login` หรือได้รหัส 403

**การออกแบบที่รองรับ:** ค่าของ `data-*` มาจาก JSON ของ `GET /api/items` ตรง ๆ (`item_label` `unit` `urgent` `status` `original_status` `seq` `attempts` `upstream` `request_id`) · ค่าที่ยังไม่มีเป็นสตริงว่าง · `override-open` render เฉพาะเมื่อบทบาทเป็น `reviewer` (ไม่ใช่แค่ซ่อนด้วย CSS) · `override-status` มี option `OK` `WARN` `ALERT` `INVALID` · element error แสดงเฉพาะเมื่อมีข้อความ · `build-stamp` = `<STUDENT_TAG> · <AI_MODE> · <commit 7 ตัว> · <UTC>` (+ ` · vast:<id>` ในโหมด GPU) อ่านจาก `GET /api/build` · `data-testid` เพิ่มเติมที่ไม่บังคับอยู่ใน CONTRACT §5.3

### 10.5 · สิ่งที่ชุดทดสอบของผู้สอนตรวจ (หมวด V · 22 คะแนน · K14)

| รหัส | ทดสอบอะไร | กติกา | คะแนน | การออกแบบที่รองรับ |
|---|---|---|---|---|
| V1 | เปิดระบบได้ · `/api/health` · ล็อกอินครบ 4 บัญชี · รหัสผิดเข้าไม่ได้ · รายการปกติได้ `OK` | — | 1 | §10.1 · §10.2 · FR-01 · FR-16 |
| V2 · V3 · V4 · V5 | กติกาเฉพาะของโจทย์ที่ค่าขอบ 3 จุดตามตารางในไฟล์โจทย์ | R1 · R2 · R3 · R4 | ข้อละ 2 | §8.2 · R4 อ่านขนาดจากไฟล์จริง |
| V6 | รายการที่เข้าหลายเงื่อนไขได้สถานะตามลำดับ | G7 | 1 | `g7Pick` §8.2 |
| V7 | ขนาดชุด 30 และ 31 · ขนาดรายการพอดีขีดจำกัดและเกิน | G1 · G2 | 1 | §7.1 ลำดับตรวจ D6 |
| V8 | ชุดด่วน 5 รายการรับ · 6 รายการปฏิเสธ · `data-urgent` ถูก | G3 | 1 | §7.2 |
| V9 | หยุด Dispatcher → ส่งปกติ 10 และด่วน 5 + 5 → เปิด → ตรวจ `data-seq` ว่าไม่มีด่วนติดกันเกิน 4 ขณะมีปกติรอ และด่วนทุกรายการถูกหยิบก่อนปกติรายการที่ 3 | G4 | 1 | §7.3 |
| V10 | `fail2` ได้ผลปกติ `data-attempts` = 3 · `poison` ได้ `ERROR` `data-attempts` = 3 · รายการอื่นในชุดได้ผลครบ | G5 | 1 | §7.4 · `X-Attempt` |
| V11 | หยุด Dispatcher → ค้าง 200 รับ · รายการที่ 201 ได้ 429 + `Retry-After: 60` · ชุดด่วนยังรับ | G6 | 1 | §7.5 |
| V12 | การแก้ผล: สิทธิ์ · เหตุผล 9 · 10 · 11 ตัวอักษร · สถานะเดิมยังอยู่ | G8 | 1 | §9.2 |
| V13 | อัตราปกติและสีแดงที่ค่าขอบ 3 จุด · ไม่นับ `INVALID` · เปลี่ยนตามการแก้ผล (1) · ไฟล์ CSV คอลัมน์ถูกและตัวเลขตรงกับ `report-row` (1) | G9 · G10 · G11 | 2 | §9.3 |
| V14 | `staff2` ไม่เห็นรายการของ `U1` · `admin1` ส่งงานและแก้ผลไม่ได้ · `staff1` เปิด `/telemetry` ไม่ได้ | G12 | 1 | §9.1 |
| V15 | ส่ง 30 รายการ → `upstream-row` 2 แถว `data-count` > 0 ทั้งคู่ และ `nginx_access.log` มี upstream 2 ที่อยู่ | — | 1 | `least_conn` §6.4 · §9.4 |
| V16 | `docker compose stop mock-ai-1` → รอ 10 วินาที → ส่ง 20 รายการ → ได้สถานะสุดท้ายที่ไม่ใช่ `ERROR` ครบ 20 | — | 1 | `proxy_next_upstream` + `network_mode: service:nginx` §6.4 |
| V17 | เปิดเว็บด้วย `BUG_MODE=1` แล้วชุดทดสอบของผู้สอนไม่ผ่านอย่างน้อย 3 กติกา (ในกลุ่ม R1–R4 และ G3–G6) | — | 1 | `makeRules(BUG_OVERRIDES)` §8.2 |

V2–V5: ถูกครบ 3 จุดได้ 2 · ผิด 1 จุดได้ 1 · ผิดตั้งแต่ 2 จุดได้ 0 · V13: ได้ส่วนละ 1 ตามวงเล็บในแถว · ข้ออื่นได้คะแนนเมื่อผ่านทุกเงื่อนไขในแถว

---

## 11. โหมด GPU บนเครื่องเช่า

| แบบ | upstream ใน NGINX | process | ใช้ใน |
|---|---|---|---|
| `c1` | `127.0.0.1:8101` | 1 process บน GPU 0 · `MAX_BATCH=1` | วัดความจุแบบที่ 1 |
| `c2` | `127.0.0.1:8101` | 1 process บน GPU 0 · micro-batching (`MAX_BATCH` > 1 · `BATCH_WAIT_MS`) | วัดความจุแบบที่ 2 |
| `c3` | `127.0.0.1:8101..810k` + `127.0.0.1:8201..820k` (k = 1–4 เท่ากันทั้ง 2 กลุ่ม) | k process ต่อ GPU | ช่วง `eval` · ความจุแบบที่ 3 · Failover |

- **serve:** FastAPI · Ultralytics ตั้ง `conf=0.10` แล้วส่งทุกกรอบที่ ≥ 0.10 · `conf_threshold` `imgsz` (และ `nms_iou`) ชุดเดียวกันทั้ง Baseline และโมเดลที่เทรน · Baseline นับ COCO `2`→`car` · `5`→`bus` · `7`→`truck`
- **eval:** ส่งทุกภาพของชุดวัดผลลับตามลำดับ `ORDER` ไปที่ `http://127.0.0.1:8080` · พร้อมกัน 4 คำขอ · 1 คำขอต่อรายการ · ไม่ส่งซ้ำ · Baseline ก่อน แล้วโมเดลที่เทรน
- **loadgen:** closed-loop think time 0 · ผู้ใช้ `u` คำขอที่ `j` ใช้ `ORDER[(u + j) % len(ORDER)]` · ขั้น N ตาม NFR-01 · หยุดเมื่อไม่ผ่าน SLO 2 ขั้นติดกัน
- **Failover:** N_f = max(1, ⌊ความจุ c3 × 0.5⌋) · ยิง 90 วินาที · วินาทีที่ 30 หยุดทุก process ของกลุ่ม GPU 1 (82xx) · ผ่านเมื่อ error ช่วง [40, 90) = 0 · หลักฐาน `failover_timeline.json` + `nginx_error.log` + heartbeat
- web บนเครื่องเราใช้ `AI_MODE=gpu` และ `AI_BASE_URL=http://host.docker.internal:18080` (SSH tunnel) · ใช้ Dispatcher และ §6 เดิมทุกตัวอักษร
- ไฟล์ผลทั้งหมดเขียนลง `~/hw/results/` ขณะรัน · ห้ามแก้หลังลบเครื่อง

---

## 12. การตัดสินใจออกแบบ (สรุปจาก CONTRACT §0.1)

| รหัส | การตัดสินใจ | เหตุผล |
|---|---|---|
| D1 | endpoint ของโมเดล = `POST /predict` multipart field `file` 1 ภาพต่อคำขอ | 1 คำขอต่อ 1 รายการ · ใช้ร่วมกันทุกผู้เรียก |
| D2 | mock ใช้ network namespace ของ nginx → upstream `127.0.0.1:8101` / `8201` | `X-Upstream` รูปแบบเดียวกับโหมด GPU · หยุด mock แล้วพอร์ตปฏิเสธทันที → Failover |
| D3 | `fail2` ตัดสินจาก `X-Attempt` | ครั้งต่าง ๆ อาจไปคนละ mock |
| D4 | R4 ใช้ขนาดที่ web อ่านจาก header ของไฟล์ตอนรับชุด · อ่านไม่ได้ → `INVALID` | "ตรวจจากภาพจริงเสมอ แม้ในโหมดจำลอง" |
| D5 | ชนิดไฟล์ของ G2 = นามสกุล + magic bytes · ไฟล์ 0 ไบต์ = ผิดชนิด | ตัดสินจากเนื้อไฟล์จริง |
| D6 | ลำดับตรวจชุด G12 → G1 → G3 → G2 → G6 | ข้อความ error คาดเดาได้ · G6 ต้องใช้ล็อก จึงตรวจท้ายสุด |
| D7 | G5 ลองซ้ำใน worker เดิม · `seq` ได้ครั้งเดียว | G4 วัดจาก `data-seq` ของการหยิบครั้งแรก |
| D8 | `original_status` ตั้งครั้งเดียว · ประวัติใน `overrides` | G8 "เก็บสถานะเดิม ผู้แก้ และเวลา" |
| D9 | แก้ผลได้เฉพาะรายการที่มีสถานะสุดท้าย · สถานะใหม่ ∈ `OK` `WARN` `ALERT` `INVALID` | รายการที่ยังไม่มีผลไม่มีอะไรให้แก้ |
| D10 | ไม่ได้ล็อกอิน → 302 `/login` · ไม่มีสิทธิ์ → 403 | ตรงข้อกำหนด §10.4 |
| D11 | reset ใช้ `TRUNCATE` ไม่ `RESTART IDENTITY` · เขียนผลด้วย `AND status = 'PROCESSING'` | คำตอบที่ค้างไม่ทับรายการใหม่ |
| D12 | ฝั่งเซิร์ฟเวอร์เรียกกติกาผ่าน `active-rules.mjs` เท่านั้น | `BUG_MODE` สลับที่จุดเดียว |
| D13 | บรรทัด error ใน predictions ใช้ `"raw": {}` `"answer": null` | schema กำหนด `raw` เป็น object |
| D14 | `/report` แสดง 2 แถว `U1` `U2` เสมอ | "1 แถวต่อ 1 หน่วยงาน" |
| D15 | Next.js ใน custom server ที่รับ `/api/*` และรัน Dispatcher ใน process เดียว | ลดจำนวน service · ตรวจสิทธิ์ก่อนถึงหน้า |
