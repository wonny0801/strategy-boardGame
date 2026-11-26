@echo off
chcp 65001 >nul
py -3.11 -V >nul 2>&1
if errorlevel 1 (
  echo Python 3.11과 Python Launcher가 필요합니다. README_KO.md를 확인하세요.
  pause
  exit /b 2
)
py -3.11 -E -s -B "%~dp0tools\win_package.py" check
set "S20_EXIT=%ERRORLEVEL%"
pause
exit /b %S20_EXIT%
