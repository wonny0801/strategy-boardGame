@echo off
chcp 65001 >nul
cd /d "%~dp0..\.."
set "REPLAY_SEED=%~1"
if "%REPLAY_SEED%"=="" set "REPLAY_SEED=19001"
py -3.11 "06_RELEASES\S20_WIN\tools\win_package.py" replay --seed %REPLAY_SEED%
if errorlevel 1 pause
