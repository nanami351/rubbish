#!/bin/bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
exec '/Applications/Visual Studio Code.app/Contents/Resources/app/bin/code' --profile 'Apple Clang' "$PWD" "$PWD/hello.cpp"
