"""Application color palettes and shared widget styling."""

from PySide6.QtGui import QPalette, QColor

from src.settings import AppSettings


def apply_theme(application, theme: str) -> None:
    """Apply a consistent dark or light palette to the Qt application."""
    if theme == AppSettings.LIGHT_THEME:
        colors = {
            "window": "#f2f4f8",
            "surface": "#ffffff",
            "surface_alt": "#e9edf4",
            "text": "#182230",
            "muted": "#667085",
            "border": "#d6dce7",
            "accent": "#3478d4",
            "accent_hover": "#2868bd",
            "accent_text": "#ffffff",
            "selection": "#d8e8ff",
        }
    else:
        colors = {
            "window": "#171a20",
            "surface": "#20242c",
            "surface_alt": "#292e38",
            "text": "#eef1f6",
            "muted": "#a3adbd",
            "border": "#363d49",
            "accent": "#5794e8",
            "accent_hover": "#6da5f2",
            "accent_text": "#ffffff",
            "selection": "#263d5d",
        }

    palette = QPalette()
    palette.setColor(QPalette.ColorRole.Window, QColor(colors["window"]))
    palette.setColor(QPalette.ColorRole.WindowText, QColor(colors["text"]))
    palette.setColor(QPalette.ColorRole.Base, QColor(colors["surface"]))
    palette.setColor(QPalette.ColorRole.AlternateBase, QColor(colors["surface_alt"]))
    palette.setColor(QPalette.ColorRole.Text, QColor(colors["text"]))
    palette.setColor(QPalette.ColorRole.Button, QColor(colors["surface_alt"]))
    palette.setColor(QPalette.ColorRole.ButtonText, QColor(colors["text"]))
    palette.setColor(QPalette.ColorRole.Highlight, QColor(colors["accent"]))
    palette.setColor(QPalette.ColorRole.HighlightedText, QColor(colors["accent_text"]))
    palette.setColor(QPalette.ColorRole.PlaceholderText, QColor(colors["muted"]))
    application.setPalette(palette)
    application.setStyleSheet(
        f"""
        QWidget {{
            color: {colors["text"]};
            background-color: {colors["window"]};
            font-family: "Ubuntu", "Noto Sans", sans-serif;
            font-size: 10pt;
        }}
        QLabel#appTitle {{
            font-size: 12pt;
            font-weight: 600;
        }}
        QLabel#timerDisplay {{
            background: transparent;
            font-family: "Ubuntu Mono", "DejaVu Sans Mono", monospace;
            font-size: 38pt;
            font-weight: 600;
        }}
        QLabel#statusLabel {{
            color: {colors["muted"]};
            font-size: 9pt;
        }}
        QPushButton {{
            background-color: {colors["surface_alt"]};
            border: 1px solid {colors["border"]};
            border-radius: 8px;
            padding: 8px 12px;
            min-height: 18px;
        }}
        QPushButton:hover {{
            border-color: {colors["accent"]};
        }}
        QPushButton:pressed {{
            background-color: {colors["selection"]};
        }}
        QPushButton:disabled {{
            color: {colors["muted"]};
        }}
        QPushButton#primaryButton {{
            background-color: {colors["accent"]};
            border-color: {colors["accent"]};
            color: {colors["accent_text"]};
            font-weight: 600;
        }}
        QPushButton#primaryButton:hover {{
            background-color: {colors["accent_hover"]};
        }}
        QPushButton#selectedPreset {{
            border: 1px solid {colors["accent"]};
            color: {colors["accent"]};
        }}
        QSpinBox {{
            background-color: {colors["surface"]};
            border: 1px solid {colors["border"]};
            border-radius: 7px;
            padding: 6px;
            min-height: 20px;
        }}
        QProgressBar {{
            background-color: {colors["surface_alt"]};
            border: none;
            border-radius: 4px;
            min-height: 8px;
            max-height: 8px;
        }}
        QProgressBar::chunk {{
            background-color: {colors["accent"]};
            border-radius: 4px;
        }}
        QToolTip {{
            background-color: {colors["surface"]};
            color: {colors["text"]};
            border: 1px solid {colors["border"]};
            padding: 4px;
        }}
        """
    )