# E2E (C1) - first 10 items of ORDER via the web (AI_MODE=gpu)

Run on 2026-12-22, phase `serve`; system = configuration c3 behind NGINX (8 workers on 2 GPUs); web on the owner's machine (port 3430) through an SSH tunnel.

| # | hidden id | request_id | x_upstream | status |
|---|---|---|---|---|
| 1 | 5bcb52a4 | 77f0eac049aad87c41762d6d34d87559 | 127.0.0.1:8104 | WARN |
| 2 | 3cf157bf | 080507854f5ea6995376f7a88fe482a7 | 127.0.0.1:8103 | OK |
| 3 | f46126c9 | 564295b1688301183196675ba3c6324b | 127.0.0.1:8203 | WARN |
| 4 | 8d0ee9c7 | f8ddf5c25ece8782b61936287461eb6b | 127.0.0.1:8101 | WARN |
| 5 | baad6cdb | 284b6105d7be2fc6f6c2b2b223d1be0b | 127.0.0.1:8104 | WARN |
| 6 | 2495286d | e920a80b0ed308d4569e4051d3c22f70 | 127.0.0.1:8204 | WARN |
| 7 | 4d11478f | 049e35baed310f4b3730ce26c212e02f | 127.0.0.1:8201 | OK |
| 8 | 3474c895 | fc857d406d575e7c33f114ac9faad003 | 127.0.0.1:8102 | ALERT |
| 9 | c5113cf3 | 719a6e38f8e2fcec73e9e782bc826696 | 127.0.0.1:8103 | ALERT |
| 10 | 2a85f9f7 | 549181b5dffc0aca5ad30908d89e1a77 | 127.0.0.1:8104 | WARN |

Every request_id above is present in `results/serving/nginx_access.log` (checked on the rented machine: 10 of 10). Upstreams of both GPU groups (81xx = GPU 0, 82xx = GPU 1) appear.
