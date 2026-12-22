# COMPARE - RoadCount (Track A)

## Validation (recomputed from `val_predictions.jsonl`)

| model | N | errors | status_agreement | wape_car | wape_bus | wape_truck |
|---|---|---|---|---|---|---|
| baseline | 458 | 0 | 49.6 | 55.9 | 169.1 | 76.9 |
| trained | 458 | 0 | 68.6 | 37.4 | 51.0 | 21.3 |

trained − baseline (status_agreement) = **19.0**

train.py select reported (direct predict, not via NGINX): {"trained_status_agreement": 68.6, "baseline_status_agreement": 49.6}

### trained: status confusion (rows = truth, columns = answer)

| truth \ answer | OK | WARN | ALERT | NULL |
|---|---|---|---|---|
| OK | 111 | 74 | 3 | 0 |
| WARN | 36 | 167 | 11 | 0 |
| ALERT | 0 | 20 | 36 | 0 |

count bias (Σ answer − Σ truth): {"car": -1039, "bus": 12, "truck": -48}

### trained: error groups (TRAINING-RECIPE §4, status mismatches only, one id may be in several)

| group | count | validation ids (≤ 10) |
|---|---|---|
| car หาย (นับขาด) | 107 | val-00341 val-00407 val-00097 val-00265 val-00441 val-00015 val-00347 val-00427 val-00438 val-00456 |
| R2 เตือนเกินจากสัดส่วนรถใหญ่ | 82 | val-00391 val-00241 val-00341 val-00407 val-00441 val-00097 val-00265 val-00347 val-00087 val-00438 |
| ข้ามเส้น T = 16 / 31 | 46 | val-00391 val-00241 val-00341 val-00346 val-00353 val-00407 val-00441 val-00097 val-00265 val-00427 |
| truck เกิน | 42 | val-00241 val-00391 val-00346 val-00330 val-00413 val-00017 val-00039 val-00069 val-00075 val-00096 |
| car ซ้ำ/เกิน | 28 | val-00391 val-00241 val-00039 val-00346 val-00109 val-00413 val-00143 val-00172 val-00320 val-00373 |
| พลาด R3 เพราะนับ truck < 8 | 20 | val-00353 val-00137 val-00215 val-00260 val-00341 val-00441 val-00156 val-00301 val-00345 val-00375 |
| bus กับ truck สับสน | 4 | val-00088 val-00201 val-00254 val-00320 |
| ระบบไม่ตอบ (answer = null) | 0 |  |

## Hidden set (no truth on this machine)

| model | lines | errors | GPU0 81xx | GPU1 82xx | conf_threshold | imgsz | OK/WARN/ALERT/NULL |
|---|---|---|---|---|---|---|---|
| baseline | 200 | 0 | 103 | 97 | [0.45] | [640] | 154/46/0/0 |
| trained | 200 | 0 | 101 | 99 | [0.45] | [640] | 60/120/20/0 |

baseline vs trained status differ on 109 ids · same conf_threshold/imgsz both rounds: True

review candidates for M4b (status flips within ±0.05 of conf_threshold, or no answer): 19 ids — owner checks the images and picks ≤ 10 with reasons

## Hidden evaluation: owner visual review (M4b)

The owner opened these hidden images personally and counted the vehicles by eye. For each id the trained model's status differs from the status the true counts give.

| Confirmed wrong ID | Reason |
|---|---|
| 58d89bd7 | เห็น car อย่างน้อย 10 คัน และ truck อย่างน้อย 6 คัน รวมอย่างน้อย 16 คัน โมเดลนับ car 9 รวม 15 จึงให้ OK ทั้งที่เข้าเกณฑ์ WARN |
| 96ef8b00 | เห็น car อย่างน้อย 11 คัน และ truck อย่างน้อย 5 คัน รวมอย่างน้อย 16 คัน โมเดลนับ car 10 รวม 15 จึงให้ OK ทั้งที่เข้าเกณฑ์ WARN |
| cf371f5f | เห็น car อย่างน้อย 11 คัน, bus 1 คัน และ truck อย่างน้อย 5 คัน รวมอย่างน้อย 17 คัน โมเดลนับ car 9 รวม 15 จึงให้ OK ทั้งที่เข้าเกณฑ์ WARN |

## Overfitting check (from `train-log.csv` and `val-log.csv`)

`train_loss` is the mean of the logged steps of each epoch; `val_loss` is the value logged at the end of that epoch (`val-log.csv`).

| epoch | train_loss | val_loss |
|---:|---:|---:|
| 1 | 4.2347 | 4.6782 |
| 12 | 2.9894 | 3.6844 |
| 30 | 2.6827 | 3.4871 |
| 50 | 2.5012 | 3.3778 |
| 55 | (not shown) | 3.3498 (lowest) |
| 74 | 2.3584 | 3.4369 (selected checkpoint) |
| 90 | 2.2610 | 3.4410 |

Reading: train_loss keeps falling to 2.26 at epoch 90 while val_loss stops improving after epoch ~55 (3.3498) and drifts up to 3.4410, so the gap grows from 0.88 (epoch 50) to 1.18 (epoch 90): mild overfitting in the last ~35 epochs. The selected checkpoint (epoch 74, chosen by validation status_agreement 68.6) is already past the val_loss minimum. Validation `status_agreement` is 68.6 against a 75 target, so the model is also under-fitting the counts (car count bias -1039 over 458 images), not only overfitting.
What to do next: (1) stop earlier or keep checkpoints by validation loss as well as the status metric, (2) add training data / stronger augmentation for small and occluded cars, (3) lower the confidence threshold only after re-measuring the status confusion matrix.
