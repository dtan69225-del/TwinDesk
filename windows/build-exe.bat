@echo off
setlocal
cd /d "%~dp0"
py -m pip install --upgrade pip
py -m pip install -r requirements.txt
py -m pip install pyinstaller
py -m PyInstaller --noconfirm --clean --onefile --name TwinDesk-Server server.py
if errorlevel 1 (
  echo Build EXE failed.
  pause
  exit /b 1
)
echo EXE created at: %CD%\dist\TwinDesk-Server.exe
pause
