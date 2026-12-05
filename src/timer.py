"""Accurate Pomodoro countdown based on a monotonic clock."""

import math
import time

from PySide6.QtCore import QObject, QTimer, Signal


class FocusTimer(QObject):
    """A countdown timer that remains accurate if event delivery is delayed."""

    tick = Signal(int)
    status_changed = Signal(str)
    finished = Signal()

    READY = "Ready"
    RUNNING = "Running"
    PAUSED = "Paused"
    COMPLETED = "Completed"
    MAX_DURATION_SECONDS = 24 * 60 * 60

    def __init__(self, duration_seconds: int = 25 * 60, parent=None):
        super().__init__(parent)
        self._validate_duration(duration_seconds)
        self._duration = duration_seconds
        self._remaining = duration_seconds
        self._deadline = None
        self._status = self.READY
        self._timer = QTimer(self)
        self._timer.setInterval(200)
        self._timer.timeout.connect(self._update_remaining)

    @property
    def duration(self) -> int:
        return self._duration

    @property
    def remaining(self) -> int:
        if self._status == self.RUNNING:
            return self._seconds_until_deadline()
        return self._remaining

    @property
    def status(self) -> str:
        return self._status

    @staticmethod
    def _validate_duration(duration_seconds: int) -> None:
        if (
            isinstance(duration_seconds, bool)
            or not isinstance(duration_seconds, int)
            or not 1 <= duration_seconds <= FocusTimer.MAX_DURATION_SECONDS
        ):
            raise ValueError("Duration must be between 1 second and 24 hours.")

    def set_duration(self, duration_seconds: int) -> None:
        """Set a new duration while the timer is stopped."""
        self._validate_duration(duration_seconds)
        if self._status in (self.RUNNING, self.PAUSED):
            raise RuntimeError("Cannot change the duration while the timer is active.")
        self._timer.stop()
        self._duration = duration_seconds
        self._remaining = duration_seconds
        self._deadline = None
        self._set_status(self.READY)
        self.tick.emit(self._remaining)

    def start(self) -> None:
        """Start a ready/completed timer, or resume a paused one."""
        if self._status == self.PAUSED:
            self.resume()
            return
        if self._status == self.RUNNING:
            return
        self._remaining = self._duration
        self._deadline = time.monotonic() + self._remaining
        self._set_status(self.RUNNING)
        self.tick.emit(self._remaining)
        self._timer.start()

    def pause(self) -> None:
        if self._status != self.RUNNING:
            return
        self._remaining = self._seconds_until_deadline()
        self._deadline = None
        self._timer.stop()
        self.tick.emit(self._remaining)
        self._set_status(self.PAUSED)

    def resume(self) -> None:
        if self._status != self.PAUSED:
            return
        self._deadline = time.monotonic() + self._remaining
        self._set_status(self.RUNNING)
        self._timer.start()

    def reset(self) -> None:
        self._timer.stop()
        self._deadline = None
        self._remaining = self._duration
        self.tick.emit(self._remaining)
        self._set_status(self.READY)

    def _seconds_until_deadline(self) -> int:
        if self._deadline is None:
            return self._remaining
        return max(0, math.ceil(self._deadline - time.monotonic()))

    def _update_remaining(self) -> None:
        self._remaining = self._seconds_until_deadline()
        self.tick.emit(self._remaining)
        if self._remaining == 0:
            self._timer.stop()
            self._deadline = None
            self._set_status(self.COMPLETED)
            self.finished.emit()

    def _set_status(self, status: str) -> None:
        if self._status != status:
            self._status = status
            self.status_changed.emit(status)