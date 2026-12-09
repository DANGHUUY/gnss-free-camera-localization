#!/bin/sh
# Dung Python cua goi V7_Plus2_RaspberryPi5; khong cai them gi.
set -eu
HERE=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
GOI=""
prev=""
for a in "$@"; do [ "$prev" = "--goi" ] && GOI="$a"; prev="$a"; done
if [ -z "$GOI" ]; then
    for c in "$HERE/../V7_Plus2_RaspberryPi5" "$HOME/V7_Plus2_RaspberryPi5" /home/pi/V7_Plus2_RaspberryPi5; do
        [ -f "$c/runtime/bin/python3.11" ] && GOI="$c" && break
    done
fi
PY="$GOI/runtime/bin/python3.11"
[ -f "$PY" ] || { echo "KHONG THAY goi V7_Plus2_RaspberryPi5. Dung: sh do.sh --goi /duong/dan" >&2; exit 2; }
[ -x "$PY" ] || chmod u+x "$PY"
unset PYTHONHOME PYTHONPATH
export PYTHONNOUSERSITE=1 PYTHONDONTWRITEBYTECODE=1 PYTHONUTF8=1 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
exec "$PY" -B "$HERE/do_pi.py" "$@"
