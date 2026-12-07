import atexit
import os
import shutil
import subprocess
import sys
from os.path import dirname
from typing import Literal, Optional

PROJECT_DIR = dirname(dirname(dirname(os.path.abspath(__file__))))
_ansi_enabled = sys.platform != "win32"


def run_shell_command(
    command: str,
    cwd: str = PROJECT_DIR,
    silent: bool = True,
) -> str:
    """Runs a shell command and returns the stdout as a string.

    The command is silent by default, meaning that it does not
    print anything to the console."""

    print(f'Running command "{command}" in directory "{cwd}"')
    try:
        p = subprocess.run(command, shell=True, cwd=cwd, capture_output=silent)
    finally:
        # Child processes can change the shared Windows console mode.
        enable_ansi()

    if silent:
        try:
            stdout = p.stdout.decode("utf-8", errors="replace")
            stderr = p.stderr.decode("utf-8", errors="replace")
        except Exception as e:
            print(f"Error when decoding p: {p}")
            raise e
    else:
        stdout = "null"
        stderr = "null"

    assert p.returncode == 0, (
        f"command '{command}' failed with exit code {p.returncode}: stderr = '{stderr}'"
    )
    return stdout.strip("\n\t ")


def enable_ansi(*, restore_on_exit: bool = False) -> None:
    global _ansi_enabled

    if sys.platform != "win32" or not sys.stdout.isatty():
        return

    import ctypes
    import msvcrt
    from ctypes import wintypes

    handle = wintypes.HANDLE(msvcrt.get_osfhandle(sys.stdout.fileno()))
    mode = wintypes.DWORD()
    kernel32 = ctypes.windll.kernel32
    ansi_flags = 0x0001 | 0x0004  # Processed output and virtual terminal processing
    # shortcut: use plain text on legacy consoles, add native colors if needed
    _ansi_enabled = bool(
        kernel32.GetConsoleMode(handle, ctypes.byref(mode))
        and kernel32.SetConsoleMode(handle, wintypes.DWORD(mode.value | ansi_flags))
    )
    if _ansi_enabled and restore_on_exit:
        atexit.register(kernel32.SetConsoleMode, handle, mode)


def pretty_print(
    text: str,
    color: Optional[Literal["red", "green", "yellow"]] = None,
    bold: bool = False,
    end: str = "\n",
) -> None:
    if _ansi_enabled and sys.stdout.isatty():
        colors = {"red": "\x1b[31m", "green": "\x1b[32m", "yellow": "\x1b[33m"}
        foreground = colors[color] if color is not None else ""
        intensity = "\x1b[1m" if bold else ""
        text = f"\x1b[0m{intensity}{foreground}{text}\x1b[0m"
    print(text, end=end, flush=True)


def print_line() -> None:
    print("-" * shutil.get_terminal_size().columns)


def pretty_input(message: str, options: list[str]) -> str:
    pretty_print(
        f"{message} ({' | '.join(options)}) ",
        color="yellow",
        end="",
    )
    return input().strip()
