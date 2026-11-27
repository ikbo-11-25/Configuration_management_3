@echo off
setlocal
cd /d "%~dp0" || exit /b 1
set "PYTHONPATH=%~dp0src"
where py >nul 2>nul
if errorlevel 1 goto use_python
py -3 -m uvm30 %*
exit /b %errorlevel%
:use_python
python -m uvm30 %*
exit /b %errorlevel%
