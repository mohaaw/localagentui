from __future__ import annotations

import sys
import time


class StatusPrinter:
    """Minimal user-facing status output."""

    def __init__(self, show_updates: bool = True):
        self.show_updates = show_updates

    def header(self, text: str) -> None:
        print(f"=== {text} ===")

    def step(self, text: str) -> None:
        if self.show_updates:
            print(f"[·] {text}")

    def success(self, text: str) -> None:
        print(f"[✓] {text}")

    def warn(self, text: str) -> None:
        print(f"[!] {text}", file=sys.stderr)

    def error(self, text: str) -> None:
        print(f"[x] {text}", file=sys.stderr)

    def spinner(self, text: str, duration: float = 0.5) -> None:
        if not self.show_updates:
            return
        frames = "|/-\\"
        end_time = time.time() + duration
        i = 0
        while time.time() < end_time:
            sys.stdout.write(f"\r{frames[i % len(frames)]} {text}")
            sys.stdout.flush()
            time.sleep(0.1)
            i += 1
        sys.stdout.write("\r   \r")

