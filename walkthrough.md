# Presentation Timer App Walkthrough (V3)

## Prerequisites
- Python 3 installed.
- Tkinter installed (usually included with Python).

## How to Run
1. Open a terminal.
2. Navigate to the project directory:
   ```bash
   cd /Users/jimstoic/Documents/antigravity/presentation-timer
   ```
3. Run the application:
   ```bash
   python3 main.py
   ```

## Usage Guide

### 1. Timer Settings
- **Mode**: Choose **Count Down** or **Count Up**.
- **Duration**: Set the total time in **HH:MM:SS**.
- **Warnings (1, 2, 3)**:
    - Set up to 3 warning thresholds in **HH:MM:SS**.
    - **Color Picker**: Click the color preview square (FG/BG) to open the picker.
    - Choose from presets or enter a HEX code (e.g., `#FF00FF`).
- **Apply Settings**: Click to save changes.

### 2. Display Window
- **Open Display Window**: Opens the timer window.
- **Force Secondary**: Automatically moves the display window to the secondary monitor and maximizes it.
- **Manual Setup**: Drag -> F11.

### 3. Controlling the Timer
- **Start / Pause / Reset**: Standard controls.
- **Live Adjustment**:
    - Use the grid of buttons below the main controls.
    - **+ / -** for Hours, Minutes, Seconds individually.

### 4. Messaging
- Type a message and click **Send**.
- Click **Clear** to remove it.

## Verification Steps
- [ ] **3 Warnings**: Set Warning 1 (1m), Warning 2 (30s), Warning 3 (10s). Verify colors change at each step.
- [ ] **Color Picker**: Click a color square, pick a preset (e.g., Blue), verify the preview updates. Apply and verify the Display Window uses that color.
- [ ] **Layout**: Check that the `+` / `-` buttons are aligned with H/M/S labels.
- [ ] **HH:MM:SS**: Verify you can set a warning for "1 hour 30 mins" (01:30:00).
