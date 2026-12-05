"""Focused tests for the countdown state machine."""

import unittest

from PySide6.QtCore import QEventLoop, QTimer
from PySide6.QtWidgets import QApplication

from src.timer import FocusTimer


class FocusTimerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.application = QApplication.instance() or QApplication([])

    @staticmethod
    def wait(milliseconds):
        event_loop = QEventLoop()
        QTimer.singleShot(milliseconds, event_loop.quit)
        event_loop.exec()

    def test_duration_validation_and_update(self):
        timer = FocusTimer(60)
        with self.assertRaises(ValueError):
            timer.set_duration(0)
        with self.assertRaises(ValueError):
            timer.set_duration(FocusTimer.MAX_DURATION_SECONDS + 1)

        timer.set_duration(90)
        self.assertEqual(timer.duration, 90)
        self.assertEqual(timer.remaining, 90)
        self.assertEqual(timer.status, FocusTimer.READY)

    def test_start_pause_resume_and_reset(self):
        timer = FocusTimer(3)
        timer.start()
        self.assertEqual(timer.status, FocusTimer.RUNNING)
        self.wait(350)
        timer.pause()
        paused_remaining = timer.remaining
        self.assertEqual(timer.status, FocusTimer.PAUSED)
        self.wait(350)
        self.assertEqual(timer.remaining, paused_remaining)

        timer.resume()
        self.assertEqual(timer.status, FocusTimer.RUNNING)
        self.wait(300)
        timer.reset()
        self.assertEqual(timer.status, FocusTimer.READY)
        self.assertEqual(timer.remaining, 3)

    def test_completion_emits_once_and_can_restart(self):
        timer = FocusTimer(1)
        completions = []
        timer.finished.connect(lambda: completions.append(True))
        timer.start()
        self.wait(1400)
        self.assertEqual(timer.status, FocusTimer.COMPLETED)
        self.assertEqual(timer.remaining, 0)
        self.assertEqual(len(completions), 1)

        timer.start()
        self.assertEqual(timer.status, FocusTimer.RUNNING)
        timer.reset()
        self.assertEqual(timer.remaining, 1)


if __name__ == "__main__":
    unittest.main()
