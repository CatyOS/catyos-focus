"""Main floating timer window and user interactions."""

import logging
import shutil
import subprocess

from PySide6.QtCore import QEvent, QPoint, Qt
from PySide6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from src.settings import AppSettings
from src.themes import apply_theme
from src.timer import FocusTimer

LOGGER = logging.getLogger(__name__)
PRESETS_MINUTES = (15, 25, 45, 60)


class FocusWindow(QMainWindow):
    """Movable full-size window for a single focus countdown."""

    def __init__(self, settings: AppSettings | None = None):
        super().__init__()
        self.settings = settings or AppSettings()
        self.focus_timer = FocusTimer(25 * 60, self)
        self._drag_offset: QPoint | None = None
        self._theme = self.settings.theme
        self._pinned = self.settings.pinned
        self._preset_buttons: dict[int, QPushButton] = {}

        self.setWindowTitle("CatyOS Focus")
        self.setMinimumSize(330, 440)
        self.resize(380, 500)
        self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, self._pinned)

        self._build_ui()
        self._update_theme_button()
        self.pin_button.setText("Pinned" if self._pinned else "Pin")
        apply_theme(QApplication.instance(), self._theme)
        self._update_time(self.focus_timer.remaining)
        self._update_status(self.focus_timer.status)
        self._set_selected_preset(25)
        self._update_preset_availability()

        self.focus_timer.tick.connect(self._update_time)
        self.focus_timer.status_changed.connect(self._update_status)
        self.focus_timer.finished.connect(self._on_finished)

    def _build_ui(self) -> None:
        central = QWidget(self)
        central.installEventFilter(self)
        self.setCentralWidget(central)

        layout = QVBoxLayout(central)
        layout.setContentsMargins(22, 16, 22, 20)
        layout.setSpacing(16)

        header = QHBoxLayout()
        title = QLabel("CatyOS Focus")
        title.setObjectName("appTitle")
        header.addWidget(title)
        header.addStretch(1)

        self.theme_button = QPushButton()
        self.theme_button.setFixedWidth(40)
        self.theme_button.setToolTip("Switch between dark and light themes")
        self.theme_button.clicked.connect(self._toggle_theme)
        header.addWidget(self.theme_button)

        self.pin_button = QPushButton()
        self.pin_button.setCheckable(True)
        self.pin_button.setChecked(self._pinned)
        self.pin_button.clicked.connect(self._toggle_pin)
        header.addWidget(self.pin_button)
        layout.addLayout(header)

        layout.addStretch(1)
        self.time_label = QLabel()
        self.time_label.setObjectName("timerDisplay")
        self.time_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.time_label.setMinimumWidth(280)
        layout.addWidget(self.time_label)

        self.progress = QProgressBar()
        self.progress.setRange(0, self.focus_timer.duration)
        self.progress.setValue(self.focus_timer.duration)
        self.progress.setTextVisible(False)
        layout.addWidget(self.progress)

        self.status_label = QLabel()
        self.status_label.setObjectName("statusLabel")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.status_label)
        layout.addStretch(1)

        preset_row = QHBoxLayout()
        preset_row.setSpacing(8)
        for minutes in PRESETS_MINUTES:
            button = QPushButton(f"{minutes} min")
            button.setCheckable(True)
            button.clicked.connect(
                lambda checked=False, value=minutes: self._choose_duration(value * 60)
            )
            self._preset_buttons[minutes] = button
            preset_row.addWidget(button)
        layout.addLayout(preset_row)

        custom_row = QHBoxLayout()
        custom_label = QLabel("Custom")
        custom_row.addWidget(custom_label)
        self.custom_minutes = QSpinBox()
        self.custom_minutes.setRange(1, 180)
        self.custom_minutes.setValue(25)
        self.custom_minutes.setSuffix(" min")
        self.custom_minutes.setToolTip("Choose a custom duration from 1 to 180 minutes")
        custom_row.addWidget(self.custom_minutes, 1)
        self.custom_button = QPushButton("Set")
        self.custom_button.setToolTip("Set the custom timer duration")
        self.custom_button.clicked.connect(
            lambda: self._choose_duration(self.custom_minutes.value() * 60)
        )
        custom_row.addWidget(self.custom_button)
        layout.addLayout(custom_row)

        action_row = QHBoxLayout()
        action_row.setSpacing(10)
        self.start_button = QPushButton("Start")
        self.start_button.setObjectName("primaryButton")
        self.start_button.setToolTip("Start or resume the focus timer")
        self.start_button.clicked.connect(self._toggle_timer)
        self.reset_button = QPushButton("Reset")
        self.reset_button.setToolTip("Reset the timer to its selected duration")
        self.reset_button.clicked.connect(self._reset_timer)
        action_row.addWidget(self.start_button, 1)
        action_row.addWidget(self.reset_button, 1)
        layout.addLayout(action_row)

    def _choose_duration(self, duration_seconds: int) -> None:
        if self.focus_timer.status in (FocusTimer.RUNNING, FocusTimer.PAUSED):
            answer = QMessageBox.question(
                self,
                "Change timer?",
                "Changing the duration will discard the current timer. Continue?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.Cancel,
                QMessageBox.StandardButton.Cancel,
            )
            if answer != QMessageBox.StandardButton.Yes:
                self._set_selected_preset(self.focus_timer.duration // 60)
                return
        self.focus_timer.set_duration(duration_seconds)
        self.progress.setRange(0, duration_seconds)
        self.progress.setValue(duration_seconds)
        self.custom_minutes.setValue(duration_seconds // 60)
        self._set_selected_preset(duration_seconds // 60)

    def _set_selected_preset(self, minutes: int) -> None:
        is_preset = minutes in self._preset_buttons
        for preset, button in self._preset_buttons.items():
            button.setChecked(preset == minutes)
        if not is_preset:
            for button in self._preset_buttons.values():
                button.setChecked(False)
        for button in self._preset_buttons.values():
            button.setObjectName("selectedPreset" if button.isChecked() else "")
            button.style().unpolish(button)
            button.style().polish(button)

    def _update_preset_availability(self) -> None:
        enabled = self.focus_timer.status not in (FocusTimer.RUNNING, FocusTimer.PAUSED)
        for button in self._preset_buttons.values():
            button.setEnabled(enabled)
        self.custom_minutes.setEnabled(enabled)
        self.custom_button.setEnabled(enabled)

    def _toggle_timer(self) -> None:
        if self.focus_timer.status == FocusTimer.RUNNING:
            self.focus_timer.pause()
        else:
            self.focus_timer.start()

    def _reset_timer(self) -> None:
        if self.focus_timer.status in (FocusTimer.RUNNING, FocusTimer.PAUSED):
            answer = QMessageBox.question(
                self,
                "Reset timer?",
                "Reset the active timer?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.Cancel,
                QMessageBox.StandardButton.Cancel,
            )
            if answer != QMessageBox.StandardButton.Yes:
                return
        self.focus_timer.reset()
        self.progress.setValue(self.focus_timer.duration)

    def _update_time(self, remaining: int) -> None:
        if self.focus_timer.duration >= 60 * 60:
            text = f"{remaining // 3600:02}:{remaining % 3600 // 60:02}:{remaining % 60:02}"
        else:
            text = f"{remaining // 60:02}:{remaining % 60:02}"
        self.time_label.setText(text)
        self.progress.setValue(remaining)

    def _update_status(self, status: str) -> None:
        messages = {
            FocusTimer.READY: "Ready",
            FocusTimer.RUNNING: "Running — stay focused",
            FocusTimer.PAUSED: "Paused",
            FocusTimer.COMPLETED: "Completed — focus session complete",
        }
        self.status_label.setText(messages[status])
        self.start_button.setText(
            "Pause"
            if status == FocusTimer.RUNNING
            else "Resume"
            if status == FocusTimer.PAUSED
            else "Start"
        )
        self._update_preset_availability()
        self._set_selected_preset(self.focus_timer.duration // 60)

    def _toggle_theme(self) -> None:
        self._theme = (
            AppSettings.LIGHT_THEME
            if self._theme == AppSettings.DARK_THEME
            else AppSettings.DARK_THEME
        )
        self.settings.theme = self._theme
        apply_theme(QApplication.instance(), self._theme)
        self._update_theme_button()

    def _update_theme_button(self) -> None:
        if hasattr(self, "theme_button"):
            self.theme_button.setText("☀" if self._theme == AppSettings.DARK_THEME else "☾")
            self.theme_button.setToolTip(
                "Switch to light theme"
                if self._theme == AppSettings.DARK_THEME
                else "Switch to dark theme"
            )

    def _toggle_pin(self, checked: bool) -> None:
        self._pinned = checked
        self.settings.pinned = checked
        self.pin_button.setText("Pinned" if checked else "Pin")
        self.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, checked)
        self.show()

    def _on_finished(self) -> None:
        QApplication.beep()
        if shutil.which("notify-send"):
            try:
                subprocess.run(
                    [
                        "notify-send",
                        "--app-name=CatyOS Focus",
                        "Focus session complete",
                        "Your timer has finished. Take a short break.",
                    ],
                    check=True,
                    timeout=3,
                    capture_output=True,
                    text=True,
                )
            except (OSError, subprocess.SubprocessError) as error:
                LOGGER.warning("Could not display desktop notification: %s", error)
        else:
            LOGGER.info("notify-send is unavailable; showing completion in the app only.")

    def eventFilter(self, watched, event):
        if watched is self.centralWidget():
            if event.type() == QEvent.Type.MouseButtonPress:
                if event.button() == Qt.MouseButton.LeftButton:
                    self._drag_offset = (
                        event.globalPosition().toPoint()
                        - self.frameGeometry().topLeft()
                    )
                    return True
            elif event.type() == QEvent.Type.MouseMove and self._drag_offset is not None:
                if event.buttons() & Qt.MouseButton.LeftButton:
                    self.move(event.globalPosition().toPoint() - self._drag_offset)
                    return True
            elif event.type() == QEvent.Type.MouseButtonRelease:
                self._drag_offset = None
        return super().eventFilter(watched, event)

    def closeEvent(self, event) -> None:
        self.focus_timer.reset()
        event.accept()