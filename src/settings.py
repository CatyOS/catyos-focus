"""Persistent application preferences."""

from PySide6.QtCore import QSettings


class AppSettings:
    """Small wrapper around QSettings for user-facing preferences."""

    DARK_THEME = "dark"
    LIGHT_THEME = "light"

    def __init__(self):
        self._settings = QSettings("CatyOS", "CatyOS Focus")

    @property
    def theme(self) -> str:
        theme = self._settings.value("appearance/theme", self.DARK_THEME, type=str)
        return theme if theme in (self.DARK_THEME, self.LIGHT_THEME) else self.DARK_THEME

    @theme.setter
    def theme(self, theme: str) -> None:
        if theme not in (self.DARK_THEME, self.LIGHT_THEME):
            raise ValueError("Theme must be 'dark' or 'light'.")
        self._settings.setValue("appearance/theme", theme)
        self._sync()

    @property
    def pinned(self) -> bool:
        return self._settings.value("window/pinned", False, type=bool)

    @pinned.setter
    def pinned(self, pinned: bool) -> None:
        self._settings.setValue("window/pinned", bool(pinned))
        self._sync()

    def _sync(self) -> None:
        self._settings.sync()
        if self._settings.status() != QSettings.Status.NoError:
            raise OSError("Could not save CatyOS Focus preferences.")