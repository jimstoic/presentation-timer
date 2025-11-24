# Presentation Timer

A robust, cross-platform presentation timer designed for professional use. It features a control panel for the operator and a clean, fullscreen display window for the presenter/audience.

## Key Features

*   **Timer Modes**: Countdown and Count Up.
*   **Multi-Stage Warnings**: 3 customizable warning levels (HH:MM:SS) with custom colors.
*   **Smart Display Control**: Automatically detects secondary screens for the display window.
*   **Live Controls**: Adjust time on the fly (+/- 10s, 1s) and send silent messages to the presenter.
*   **Cross-Platform**: Runs on macOS and Windows.

## Installation

### macOS
1.  Download the latest release or build from source.
2.  Run `Presentation Timer.app`.

### Windows
1.  Clone the repository.
2.  Run `build_windows.bat` to generate the `.exe`.
3.  Run `dist/Presentation Timer.exe`.

### Running from Source (Python)
```bash
pip install -r requirements.txt
python main.py
```

## Development

### Prerequisites
*   Python 3.10+
*   `tkinter` (usually included with Python)

### Setup
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Build (macOS)
```bash
python3 setup.py py2app
```

### Build (Windows)
Run `build_windows.bat`.

## License
MIT
