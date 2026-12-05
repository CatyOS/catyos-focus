"""CatyOS Focus application entry point."""

import logging
import sys

from PySide6.QtWidgets import QApplication

from src.settings import AppSettings
from src.themes import apply_theme
from src.window import FocusWindow


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    application = QApplication(sys.argv)
    application.setApplicationName("CatyOS Focus")
    application.setOrganizationName("CatyOS")
    application.setApplicationVersion("0.1.0")
    application.setQuitOnLastWindowClosed(True)
    settings = AppSettings()
    apply_theme(application, settings.theme)
    window = FocusWindow(settings)
    window.show()
    return application.exec()


if __name__ == "__main__":
        raise SystemExit(main())
