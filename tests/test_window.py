"""Basic window control and preference persistence tests."""

import tempfile
import unittest
from unittest.mock import patch

from PySide6.QtCore import QSettings, Qt
from PySide6.QtWidgets import QApplication, QMessageBox

from src.settings import AppSettings
from src.timer import FocusTimer
from src.window import FocusWindow


class FocusWindowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config_dir = tempfile.TemporaryDirectory()
        QSettings.setPath(
            QSettings.Format.NativeFormat,
            QSettings.Scope.UserScope,
            cls.config_dir.name,
        )
        cls.application = QApplication.instance() or QApplication([])
        cls.settings = AppSettings()
        cls.settings.theme = AppSettings.DARK_THEME
        cls.settings.pinned = False

    @classmethod
    def tearDownClass(cls):
        cls.config_dir.cleanup()

    def setUp(self):
        AppSettings().theme = AppSettings.DARK_THEME
        AppSettings().pinned = False
        self.window = FocusWindow(AppSettings())

    def tearDown(self):
        self.window.close()

    def test_preset_custom_duration_and_progress(self):
        self.window._choose_duration(45 * 60)
        self.assertEqual(self.window.focus_timer.duration, 45 * 60)
        self.assertEqual(self.window.progress.maximum(), 45 * 60)

        self.window.custom_minutes.setValue(12)
        self.window.custom_button.click()
        self.assertEqual(self.window.focus_timer.duration, 12 * 60)
        self.assertEqual(self.window.time_label.text(), "12:00")

    def test_pin_and_theme_persist(self):
        self.window.pin_button.click()
        self.assertTrue(
            self.window.windowFlags()
            & Qt.WindowType.WindowStaysOnTopHint
        )
        self.assertTrue(AppSettings().pinned)

        self.window.theme_button.click()
        self.assertEqual(AppSettings().theme, AppSettings.LIGHT_THEME)

    def test_timer_controls_update_status(self):
        self.window._choose_duration(1)
        self.window.start_button.click()
        self.assertEqual(self.window.focus_timer.status, FocusTimer.RUNNING)
        self.assertEqual(self.window.start_button.text(), "Pause")
        self.window.start_button.click()
        self.assertEqual(self.window.focus_timer.status, FocusTimer.PAUSED)
        self.assertEqual(self.window.start_button.text(), "Resume")
        with patch(
            "src.window.QMessageBox.question",
            return_value=QMessageBox.StandardButton.Yes,
        ):
            self.window.reset_button.click()
        self.assertEqual(self.window.focus_timer.status, FocusTimer.READY)

    def test_completion_feedback_handles_missing_notification_service(self):
        with (
            patch("src.window.QApplication.beep") as beep,
            patch("src.window.shutil.which", return_value=None),
            patch("src.window.subprocess.run") as notify,
        ):
            self.window._on_finished()
        beep.assert_called_once_with()
        notify.assert_not_called()

        with (
            patch("src.window.QApplication.beep"),
            patch("src.window.shutil.which", return_value="/usr/bin/notify-send"),
            patch("src.window.subprocess.run") as notify,
        ):
            self.window._on_finished()
        notify.assert_called_once()

    def test_pin_keeps_full_window_size_and_position(self):
        self.window.show()
        self.application.processEvents()
        original_size = self.window.size()
        original_position = self.window.pos()

        self.window.pin_button.click()
        self.application.processEvents()
        self.assertEqual(self.window.size(), original_size)
        self.assertEqual(self.window.pos(), original_position)
        self.assertTrue(self.window.time_label.isVisible())
        self.assertTrue(self.window.progress.isVisible())
        self.assertTrue(self.window.status_label.isVisible())
        self.assertTrue(self.window.windowFlags() & Qt.WindowType.WindowStaysOnTopHint)
        self.window.pin_button.click()
        self.application.processEvents()
        self.assertEqual(self.window.size(), original_size)
        self.assertEqual(self.window.pos(), original_position)
        self.assertFalse(self.window.windowFlags() & Qt.WindowType.WindowStaysOnTopHint)


if __name__ == "__main__":
    unittest.main()
