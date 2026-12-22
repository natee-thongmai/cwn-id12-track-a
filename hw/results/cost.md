# Cost Report - RoadCount (Track A) (`hw-12a-d8oh99`)

- **Instance ID:** `67256013` (Japan offer, Japan, JP)
- **Label:** `hw-12a-d8oh99`
- **Hardware:** `2 x NVIDIA GeForce RTX 4090 (24 GB each)` - 32 vCPU, 96 GB RAM - 50 GB disk
- **Image:** `pytorch/pytorch:2.8.0-cuda12.8-cudnn9-runtime`
- **Status:** **DESTROYED** (`vastai show instances` = 0 rows, saved in `evidence/live/instances_empty.txt`)

## Rental period and rates

| item | value |
|---|---|
| created (`start_date`, UTC) | `2026-12-22T04:22:48Z` |
| `vast_instance_end.json` saved, then destroyed (UTC) | `2026-12-22T06:25:46Z` |
| GPU rate (`dph_base`) | `$0.6750 /h` |
| disk rate (`storage_total_cost`) | `$0.0651 /h` |
| total rate (`dph_total`) | **`$0.7401 /h`** |

## Cost (rows of this instance in `evidence/live/vast_billing.csv`)

| item | CSV row | USD |
|---|---|---:|
| GPU charge (hours x rate) | `GPU charge, 2.046 h` | `$1.381` |
| Disk (storage charge) | `storage charge` | `$0.136` |
| Data transfer (upload + download) | `upload charge + download charge` | `$0.010` |
| **Total** | | **`$1.527`** |

Total from the CSV rows of instance `67256013`: **$1.527**. The account-wide CSV also lists an unrelated earlier instance (66902582, Dec 20); it is not part of this track and is not counted here.