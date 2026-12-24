@echo off
setlocal DisableDelayedExpansion
where py.exe >nul 2>&1
if errorlevel 1 goto use_python
py -3 "%~dp0main.py" %*
exit /b %errorlevel%

:use_python
python "%~dp0main.py" %*
exit /b %errorlevel%
