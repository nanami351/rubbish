#!/usr/bin/env bash
set -eo pipefail
unset CDPATH
cd -- "$(dirname -- "$0")"
# shellcheck source=tools/eim.sh
source ../tools/eim.sh

mode=run
case "${1:-}" in
    --build-only) mode=build; shift ;;
    --server-only) mode=server; shift ;;
esac
if [[ $mode == build && $# -gt 0 || ${1:-} == --build-only || ${1:-} == --server-only ]]; then
    echo "Usage: ./run.sh --build-only | ./run.sh [--server-only] [esp-emu arguments...]" >&2
    exit 2
fi

if [[ $mode != server ]]; then
    run_idf build merge-bin
fi
firmware=build/merged-binary.bin
if [[ ! -s $firmware ]]; then
    echo "Missing or empty $firmware. Run ./run.sh --build-only first." >&2
    exit 1
fi
if [[ $mode == build ]]; then
    exit 0
fi

args=(--chip esp32s3 --firmware "$firmware" --psram-size 16M)

# Allow an explicit network backend without repeating --net.
net=user,net=10.0.2.0/24
for arg in "$@"; do
    case "$arg" in
        --net|--net=*) net= ;;
        --gdb|--gdb=*)
            # idf.py clean can leave a merged image behind without its ELF.
            elf=build/hello_world.elf
            if [[ ! -s $elf || $elf -nt $firmware ]]; then
                echo "Missing ELF or stale firmware. Run ./run.sh --build-only first." >&2
                exit 1
            fi ;;
    esac
done
if [[ -n $net ]]; then
    args+=(--net "$net")
fi

# An explicitly empty ESP_EMU_SD disables the optional card.
sd=${ESP_EMU_SD-sdcard.img}
if [[ -f $sd ]]; then
    if [[ $sd == *,* ]]; then
        echo "SD image paths cannot contain a comma: $sd" >&2
        exit 2
    fi
    args+=(--sd "$sd,ro,cs=14")
elif [[ -n $sd ]]; then
    echo "No SD image at $sd, starting without SD." >&2
fi

# The debug adapter must own the emulator process directly.
emu_path=$(eim_tool esp-emu)
exec "$emu_path" "${args[@]}" "$@"
