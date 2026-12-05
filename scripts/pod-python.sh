#!/bin/bash
# On a rented GPU machine (run there, in /opt/dream): uv, Dream's Python packages, and the PyTorch build the machine's
# driver can run. Shared by dream-cloud (the live renderer) and the subconscious's clip pod (#319, subconscious_cloud.py).
set -euo pipefail
nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
command -v uv >/dev/null || [ -x /root/.local/bin/uv ] || curl -LsSf https://astral.sh/uv/install.sh | sh >/dev/null
export PATH=/root/.local/bin:$PATH
cd /opt/dream
uv sync --frozen --no-dev >/var/log/dream-setup.log 2>&1 || { tail -20 /var/log/dream-setup.log; exit 1; }
# Dream's locked PyTorch is built for CUDA 13; a machine with an older driver (many RunPod hosts) gets the newest
# PyTorch build its driver can run (#104)
drv=$(nvidia-smi | sed -n 's/.*CUDA Version: *\([0-9]*\.[0-9]*\).*/\1/p' | head -n1)
case "$drv" in
  13.*) pick="" ;;
  12.9) pick="2.13.0 cu129" ;;
  12.8) pick="2.11.0 cu128" ;;
  12.6|12.7) pick="2.14.1 cu126" ;;
  *) echo "✖ Driver with CUDA $drv is too old for Dream (12.6 at least)"; exit 1 ;;
esac
if [ -n "$pick" ]; then
  set -- $pick
  echo "CUDA $drv: PyTorch $1 ($2)"
  uv pip install --python .venv/bin/python "torch==$1" --index-url "https://download.pytorch.org/whl/$2" >>/var/log/dream-setup.log 2>&1 \
    || { tail -20 /var/log/dream-setup.log; exit 1; }
fi
