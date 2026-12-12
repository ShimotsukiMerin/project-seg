#!/usr/bin/env sh
set -eu

script_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
root_dir=$(CDPATH= cd -- "$script_dir/.." && pwd)

python_bin=${PYTHON:-/usr/bin/python3}

PYTHONPATH="$root_dir/src${PYTHONPATH:+:$PYTHONPATH}" "$python_bin" -m nuitka \
    --mode=onefile \
    --include-package=modules \
    --output-dir="$script_dir" \
    --output-filename=hu57 \
    "$root_dir/src/main.py"
