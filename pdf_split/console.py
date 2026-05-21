from __future__ import annotations

import sys
from datetime import datetime


class ConsoleLogger:
    def __init__(self) -> None:
        self._progress_active = False
        self._last_progress_line = ""

    def log(self, message: str) -> None:
        self.clear_progress_line()
        print(f"[{self._timestamp()}] {message}", flush=True)

    def show_progress(self, prefix: str, current: int, total: int, detail: str = "") -> None:
        if total <= 0:
            return

        bar_width = 28
        ratio = min(max(current / total, 0), 1)
        filled = int(bar_width * ratio)
        bar = "#" * filled + "-" * (bar_width - filled)
        detail_suffix = f" - {detail}" if detail else ""
        line = f"[{self._timestamp()}] {prefix} [{bar}] {current}/{total} ({ratio * 100:5.1f}%){detail_suffix}"

        self._last_progress_line = line
        self._progress_active = True
        sys.stdout.write(f"\r{line}")
        sys.stdout.flush()

    def finish_progress(self) -> None:
        if not self._progress_active:
            return

        sys.stdout.write("\n")
        sys.stdout.flush()
        self._progress_active = False
        self._last_progress_line = ""

    def clear_progress_line(self) -> None:
        if not self._progress_active:
            return

        sys.stdout.write("\n")
        sys.stdout.flush()
        self._progress_active = False
        self._last_progress_line = ""

    @staticmethod
    def _timestamp() -> str:
        return datetime.now().strftime("%H:%M:%S")
