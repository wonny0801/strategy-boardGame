@echo off
chcp 65001 >nul
cd /d "%~dp0..\.."
py -3.11 "06_RELEASES\S20_WIN\tools\win_package.py" check
pause
