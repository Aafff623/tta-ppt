@echo off
where py >nul 2>nul
if %errorlevel%==0 (
  py -3 "%~dp0tta_ppt.py" %*
  exit /b %errorlevel%
)
where python >nul 2>nul
if %errorlevel%==0 (
  python "%~dp0tta_ppt.py" %*
  exit /b %errorlevel%
)
echo tta-ppt requires Python 3.10 or newer. 1>&2
exit /b 1
