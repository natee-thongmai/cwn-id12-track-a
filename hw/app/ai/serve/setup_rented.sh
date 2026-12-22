#!/usr/bin/env bash
set -euo pipefail
# Run on the rented Ubuntu host after installing its CUDA-enabled PyTorch.
sudo apt-get update
sudo apt-get install -y libgl1 libglib2.0-0 nginx
python3 -m pip install -r "$(dirname "$(realpath "$0")")/requirements.txt"
python3 - <<'PY'
import torch
available, count = torch.cuda.is_available(), torch.cuda.device_count()
print(f'torch.cuda.is_available()={available}; device_count={count}')
if not available or count != 2:
    raise SystemExit('Expected CUDA True and exactly 2 GPUs')
PY
