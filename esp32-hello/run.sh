#!/usr/bin/env bash
set -eo pipefail
cd -- "$(dirname -- "$0")"
export PATH="$HOME/.local/bin:$PATH"
unset VIRTUAL_ENV PYTHONHOME
source "${IDF_PATH:-$HOME/esp/esp-idf}/export.sh" >/dev/null
"$IDF_PYTHON_ENV_PATH/bin/python3" "$IDF_PATH/tools/idf.py" -G Ninja -B build build merge-bin
args=(--chip esp32s3 --firmware build/merged-binary.bin --psram-size 16M)
sd=${ESP_EMU_SD:-sdcard.img}
if [[ -f $sd ]]; then
    args+=(--sd "$sd,ro,cs=14")
else
    echo "No SD image at $sd, starting without SD" >&2
fi
exec "${ESP_EMU_PATH:-esp-emu}" "${args[@]}" --net user "$@"
