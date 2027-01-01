#!/usr/bin/env bash
# Shared by the Bash launchers. Keep EIM's activation output out of GDB/MI and LSP.
require_eim() {
    if ! command -v eim >/dev/null 2>&1; then
        echo "ESP-IDF Installation Manager (eim) not found in PATH." >&2
        return 1
    fi
}

eim_tool() {
    local path
    require_eim || return 1
    # Read the whole stream: an early exit can give eim SIGPIPE under pipefail.
    if ! path=$(RUBBISH_TOOL="$1" eim run 'command -v "$RUBBISH_TOOL"' |
        awk -F/ -v tool="$1" '/^\// && $NF == tool {path=$0} END {print path}') ||
        [[ ! -f $path || ! -x $path ]]; then
        echo "Cannot find executable $1. Check eim list and the selected toolchain." >&2
        return 1
    fi
    printf '%s\n' "$path"
}

run_idf() {
    local actions
    require_eim || return 1
    # eim run takes a single Bash command. Quote each action separately.
    printf -v actions ' %q' "$@"
    eim run '"$IDF_PYTHON_ENV_PATH/bin/python3" "$IDF_PATH/tools/idf.py"'"$actions"
}
