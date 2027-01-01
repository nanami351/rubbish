#!/usr/bin/env bash
set -eo pipefail
unset CDPATH
cd -- "$(dirname -- "$0")"
exec ../tools/dev emu CMakeLists.txt "$@"
