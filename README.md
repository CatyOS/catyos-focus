# CatyOS Focus

CatyOS Focus is a full-size desktop Pomodoro timer for CatyOS Linux and other
Linux desktops. It is built with Python and PySide6, and keeps the complete
timer interface available while you work.

## Features

- Presets for 15, 25, 45, and 60 minutes, plus custom sessions from 1 to 180
  minutes.
- Start, pause, resume, and reset controls with an elapsed-time-based countdown.
- Pin the full-size window above other application windows.
- Background dragging and sensible resizing in the full window.
- Dark and light themes, with the selected theme and pin preference persisted.
- Progress indicator, clear timer status, completion message, and desktop
  notification when `notify-send` is available.
- No application icon is required.

## Screenshots

### Full-size interface

![CatyOS Focus full-size timer interface](assets/screenshots/img.png)
![CatyOS Focus full-size timer interface](assets/screenshots/full_img.png)


## Requirements

- Python 3.10 or newer.
- PySide6 6.6 or newer.
- Optional: `notify-send` (usually provided by `libnotify`) for desktop
  completion notifications. The in-app completion message and sound still
  work without it.

## Development installation

From the project root, create and activate a virtual environment and install
the application dependency:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Running

Run the application from the project root:

```sh
python -m src.main
```

On Linux, use the window manager's title bar to resize the window; drag a blank
area inside the application to move it. Pin keeps the full-size window above
other windows. The saved pin preference is restored on the next launch.

## Tests

Run the timer and UI tests with:

```sh
python -m unittest discover -s tests -v
```

## Project structure

```text
assets/
  icons/                 Optional application icons
  screenshots/           Application screenshots
packaging/
  catyos-focus.desktop   Linux desktop entry
src/
  main.py                Application entry point
  settings.py            QSettings preferences
  themes.py              Dark and light palettes
  timer.py               Monotonic-clock countdown
  window.py              Main window and controls
tests/
  test_timer.py          Timer behavior tests
```

## Arch Linux packaging

The repository includes a `PKGBUILD` for version 0.1.0. After creating and
publishing the matching `v0.1.0` source tag, build and install locally with:

```sh
makepkg -si
```

The package installs the Python sources under `/usr/lib/catyos-focus`, the
`catyos-focus` launcher under `/usr/bin`, and the desktop entry under
`/usr/share/applications`.

## Contributing

Contributions are welcome. Please keep changes focused, follow PEP 8, add or
update tests for behavior changes, and run the test command above before
opening a pull request.

## License

This project is distributed under the MIT License. See [LICENSE](LICENSE).
