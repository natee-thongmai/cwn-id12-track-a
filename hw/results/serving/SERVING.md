# SERVING.md - RoadCount (Track A, config c1/c2/c3)

Measured on instance 67256013 (2x RTX 4090, Japan), YOLO11s `best.pt`, load generator on the same machine against NGINX :8080. Level = N concurrent users, warm-up 10 s + measure 60 s. SLO: p95 latency <= 500 ms, error rate < 1 %. Raw data: `loadgen_raw.jsonl.gz`, per-level numbers: `summary.json`.

## Capacity (max N that passes the SLO)

| Config | What runs | Capacity (N) | Throughput at capacity | p95 at capacity |
|---|---|---:|---:|---:|
| c1 | 1 worker on GPU 0, `MAX_BATCH=1` (no batching) | **16** | 43.4 req/s | 391 ms |
| c2 | 1 worker on GPU 0, `MAX_BATCH=32`, wait 5 ms | **16** | 53.6 req/s | 348 ms |
| c3 | 8 workers (4 per GPU, GPU 0 :8101-8104, GPU 1 :8201-8204) behind NGINX `least_conn` | **64** | 261.0 req/s | 346 ms |

Ratios: **c2 / c1 = 16 / 16 = 1.0x** (batching did not move the capacity on the N grid 1, 2, 4, 8, 16, 32, 48), **c3 / c2 = 64 / 16 = 4.0x** (more workers on two GPUs). Error rate was 0.0 % at every level of all three configs. The grid is coarse (16 -> 32 and 64 -> 96): the true capacity lies between the last passing and the first failing level.

## Settings actually used

- Workers: 1 process on GPU 0 for c1 and c2, 4 per GPU for c3 (`WORKERS_PER_GPU`); `MAX_BATCH` 1 (c1) / 32 (c2, c3), `BATCH_WAIT_MS=5`.
- NGINX: `least_conn`, `max_fails=1 fail_timeout=10s` on each upstream (the c1/c2 config files list only the single worker port 8101).
- Inference settings from the run: `conf_threshold` and `imgsz` from `train-config.json` (0.45, 640), the same for every request.
- Failover (c3): N_f = max(1, floor(64 x 0.5)) = 32 users for 90 s, the four GPU-1 workers (8201-8204) stopped at t0+30 s (30.0 s measured). Errors: 0 in 0-30 s, 0 in 30-40 s, **0 in 40-90 s** -> pass.

## Bottleneck (with numbers)

- **c1 is bound by one worker.** Throughput stops growing at about 43-44 req/s from N=2 (43.5) to N=48 (44.3), so each extra user only adds queueing: p95 goes 38 ms (N=1) -> 391 ms (N=16) -> 764 ms (N=32, fails the 500 ms limit).
- **c2 batching helps a little but not enough to change the grid result.** At N=32 c2 reaches 59.4 req/s against 43.8 for c1 (+36 %) and its p95 is lower (614 vs 764 ms), but it is still above 500 ms, so capacity stays at 16.
- **c3 scales with workers until the machine saturates.** Throughput climbs 18.9 -> 261.0 req/s (N=1 -> 64) and then flattens at 261.7 (N=96) and 257.9 (N=128) while p95 rises to 528 and 700 ms: after N=64 added users only wait. That plateau is about 6.0x c1's (43.6) and 4.2x c2's best throughput (62.6 at N=48), below the 8x that eight workers would give with linear scaling, so one shared resource (GPU or host CPU of the rented machine) limits it; we did not profile which. Errors were 0.0 % at every level, so no request failed; the network was not measured separately, so we cannot rule it out as a contributor.

## Notes and limits (read with the numbers)

- `nginx_error.log` has 81 `no live upstreams` 502 responses between 05:50:05.595 and 05:50:15.809 UTC (the first row at 05:50:05.006 lists all eight workers). They are not in `loadgen_raw.jsonl.gz` (all load-test requests there are HTTP 200), so no measured level is affected; the cause was not investigated (it falls in the load phase, probably requests sent while the cluster was restarting between configurations).
- `gpu-failover.gif` was recorded after the failover event (disclosed), and `loadgen_raw.jsonl.gz` is gzipped because the plain file exceeded the repository size guidance.