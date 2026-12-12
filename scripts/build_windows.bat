@echo off
setlocal

if "%PYTHON%"=="" (
    set "PYTHON=python"
)

"%PYTHON%" "%~dp0build_windows.py"
