@echo off
cd /d "%~dp0"
where py >nul 2>nul
if errorlevel 1 goto python
py -3 launch.py
goto done
:python
where python >nul 2>nul
if errorlevel 1 goto missing
python launch.py
goto done
:missing
echo Install Python 3 from https://www.python.org/downloads/ and try again.
:done
if errorlevel 1 pause
