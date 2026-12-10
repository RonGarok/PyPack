from __future__ import annotations

from collections.abc import Callable
from typing import Any

from PySide6.QtCore import QThread, Signal


class TaskThread(QThread):
    """Run a blocking task away from the Qt event loop and forward failures."""

    result_ready = Signal(object)
    error_occurred = Signal(str)

    def __init__(self, task: Callable[..., Any], *args: Any):
        super().__init__()
        self.task = task
        self.args = args

    def run(self) -> None:
        try:
            self.result_ready.emit(self.task(*self.args))
        except Exception as exc:
            self.error_occurred.emit(str(exc) or exc.__class__.__name__)
