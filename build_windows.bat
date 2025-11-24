@echo off
echo Creating virtual environment...
python -m venv venv
call venv\Scripts\activate

echo Installing dependencies...
pip install -r requirements.txt

echo Building executable...
pyinstaller --noconfirm --onefile --windowed --name "Presentation Timer" --add-data "src;src" main.py

echo Build complete! Executable is in the 'dist' folder.
pause
