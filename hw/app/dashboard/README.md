# Evidence tools

Install Playwright and Chromium; `ffmpeg`, `ffprobe`, `ssh`, `scp`, and `vastai` must be available. Set `VAST_STORAGE_STATE` to a storage-state file outside the repository. Review the Vast page for private fields before recording: the filter covers common field names, inputs and email patterns, but UI changes may require more selectors in `privacy.cjs`.

On the rented host run `python3 collector.py` with `HW_ROOT`, `EVIDENCE_ROOT`, and `EVAL_TOTAL` as needed. Tunnel port 8765 to localhost. Set `DATA_URL=http://127.0.0.1:8765/`, `NONCE`, `PHASE=train` or `eval`, `VAST_STORAGE_STATE`, `SCP_DEST` (remote frames directory), and optionally `FRAMES_DIR`, then run `node capture.cjs`. Capture stops on transfer failure: promptly retry any missing frames. `ONCE=1` captures one frame. Supported CSV fields are `epoch`, `train_loss` or `train/box_loss`, `val_loss` or `val/box_loss`, and `val_metric` or `status_agreement`. Predictions without upstream information appear under `unknown`.

`python3 xfer.py SOURCE DEST [--chunk-size BYTES]` resumes a local partial `.tmp`; use `--remote` and `XFER_HOST` for SSH. Run `mk_timelapse.sh TIMELAPSE_DIR` on the rented host. Convert a recording with `node gif.cjs INPUT OUTPUT [SECONDS]`. For backcheck set `NONCE`, `VAST_STORAGE_STATE`, `OUTPUT`, and optionally `BILLING_URL`/`VAST_URL`, then run `node backcheck.cjs`; visually check that the billing row and empty instances are visible. `destroy.sh INSTANCE_ID instances_empty.txt` destroys the specified instance without prompting and records the listing. Only use after teardown.

Tests: `node --test test.cjs`. Live GPU, Vast, transfer, timing and video evidence must be verified during the real run; mock tests do not prove these.
