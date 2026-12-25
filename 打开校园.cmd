@echo off
setlocal
cd /d "%~dp0"
where pythonw.exe >nul 2>nul
if not errorlevel 1 (
  start "" pythonw.exe "tools\serve.py" --open
  exit /b
)
if exist "%USERPROFILE%\miniconda3\pythonw.exe" (
  start "" "%USERPROFILE%\miniconda3\pythonw.exe" "tools\serve.py" --open
  exit /b
)
py -3 "tools\serve.py" --open
if errorlevel 1 pause
