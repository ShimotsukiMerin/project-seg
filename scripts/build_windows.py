import os
import shutil
import subprocess
import sys
from pathlib import Path


def main():
    script_dir = Path(__file__).resolve().parent
    root_dir = script_dir.parent
    source = root_dir / "src" / "main.py"
    compiler = os.environ.get("HU57_W1ND0W5_C0MP1L3R", "zig").lower()
    compiler_arg = {
        "zig": "--zig",
        "msvc": "--msvc=latest",
        "mingw": "--mingw64",
    }.get(compiler)
    if compiler_arg is None:
        raise SystemExit(1)

    cmd = [
        sys.executable,
        "-m",
        "nuitka",
        "--mode=onefile",
        compiler_arg,
        "--assume-yes-for-downloads",
        "--include-package=modules",
        f"--output-dir={script_dir}",
        "--output-filename=hu57.exe",
        str(source),
    ]

    env = os.environ.copy()
    env["PYTHONPATH"] = str(root_dir / "src") + os.pathsep + env.get("PYTHONPATH", "")
    if compiler == "zig":
        zig_cache = script_dir / ".zig-cache"
        shutil.rmtree(zig_cache, ignore_errors=True)
        env["ZIG_GLOBAL_CACHE_DIR"] = str(zig_cache / "global")
        env["ZIG_LOCAL_CACHE_DIR"] = str(zig_cache / "local")
    raise SystemExit(subprocess.call(cmd, cwd=str(root_dir), env=env))


if __name__ == "__main__":
    main()
