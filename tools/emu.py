"""Project-local ESP-IDF build metadata and esp-emu launch policy (called by tools/dev)."""

import fcntl
import json
import os
from pathlib import Path
import socket
import subprocess
import sys

BUILD = Path("build")
FIRMWARE = BUILD / "merged-binary.bin"
PROFILE = Path("esp-emu.json")
DSI_PORT = 5597


def application(target):
    meta = json.loads((BUILD / "project_description.json").read_text())
    if meta["target"] != target or Path(meta["project_path"]).resolve() != Path.cwd():
        sys.exit("Build belongs to another target or directory. Fullclean and rebuild.")
    elf = BUILD / meta["app_elf"]
    if elf.parent != BUILD or elf.suffix != ".elf" or not elf.stat().st_size:
        sys.exit("Invalid application ELF. Rebuild first.")
    return elf


def link(name, target):
    path = BUILD / name
    if path.is_symlink():
        path.unlink()
    path.symlink_to(target)  # Never overwrite an unrelated regular file.


def check_port(host, port):
    # Probing with connect() would consume a real GDB or co-simulation connection.
    with socket.socket() as probe:
        probe.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            probe.bind((host, port))
        except OSError as exc:
            sys.exit(f"Cannot use {host}:{port}: {exc}")


def start_panel():
    viewer = Path(os.getenv("ESP_EMULATOR_DIR", "~/esp/esp-emulator")).expanduser() / "tools/cosim-tcp.py"
    if not viewer.is_file():
        sys.exit(f"Missing {viewer}. Set ESP_EMULATOR_DIR to the esp-emulator checkout.")
    output = Path(os.getenv("ESP_EMU_PNG") or "/tmp/nanami-display.png")
    if not output.parent.is_dir():
        sys.exit(f"Missing display output directory: {output.parent}")
    if output.is_symlink() or (output.exists() and not output.is_file()):
        sys.exit(f"Invalid display output: {output}")
    # Serialize consumers during startup, including across different projects.
    lock = os.open(__file__, os.O_RDONLY)
    try:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        sys.exit("Another DSI session is active.")
    os.set_inheritable(lock, True)
    check_port("127.0.0.1", DSI_PORT)
    # The official client retries for 5 s and flushes the last frame on EOF.
    subprocess.Popen([sys.executable, "-B", viewer, str(DSI_PORT), "dsi-view", "--out", output],
                     pass_fds=(lock, 9))


def main(action, target, tool, *extra):
    elf = application(target)
    print(f"{Path.cwd().name}: {target} {elf}", file=sys.stderr)
    if action == "gdb":
        os.execv(tool, [tool, elf, *extra])
    if not FIRMWARE.stat().st_size or elf.stat().st_mtime_ns > FIRMWARE.stat().st_mtime_ns:
        sys.exit("Empty or stale firmware. Run Build and merge-bin.")
    if action == "prepare":
        link(".vscode.elf", elf.name)
        link(".vscode-gdb", tool)
        return

    config = json.loads(PROFILE.read_text()) if PROFILE.exists() else {}
    if not isinstance(config, dict) or config.keys() - {"sd", "dsi"}:
        sys.exit("Expected an esp-emu.json object with optional sd and dsi keys.")
    sd = config.get("sd", "ro,cs=14" if target == "esp32s3" else None)
    dsi = config.get("dsi", False)
    if sd not in (None, "ro", "rw", "ro,cs=14") or type(dsi) is not bool:
        sys.exit("Invalid esp-emu.json. Check the sd and dsi options.")
    if action == "display" and not dsi:
        sys.exit("This project has no DSI profile.")
    args = [tool, "--chip", target, "--firmware", FIRMWARE]
    flags = {arg.partition("=")[0] for arg in extra}
    if "--psram-size" not in flags:
        args += ["--psram-size", "16M" if target == "esp32s3" else "32M"]
    if "--net" not in flags:
        args += ["--net", "user,net=10.0.2.0/24"]
    image = os.getenv("ESP_EMU_SD", "sdcard.img")
    if sd and image and "--sd" not in flags:
        if "," in image:
            sys.exit("SD image paths cannot contain commas.")
        if Path(image).is_file():
            args += ["--sd", image if sd == "rw" else f"{image},{sd}"]
        else:
            print(f"No SD image at {image}, starting without SD.", file=sys.stderr)
    for i, arg in enumerate(extra):
        if arg == "--gdb" or arg.startswith("--gdb="):
            port = int(extra[i + 1] if arg == "--gdb" else arg.split("=", 1)[1])
            check_port("0.0.0.0", port)
    if dsi and "--cosim-tcp" not in flags:
        args += ["--cosim-tcp", f"127.0.0.1:{DSI_PORT}"]
        start_panel()
    # Preserve the PID owned by cppdbg, even when the adapter stops it with SIGKILL.
    os.execv(tool, [*args, *extra])


if __name__ == "__main__":
    try:
        main(*sys.argv[1:])
    except (OSError, ValueError, KeyError, IndexError, OverflowError) as error:
        sys.exit(f"esp-emu setup failed: {error}")
