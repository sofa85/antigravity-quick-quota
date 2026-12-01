@echo off
setlocal
set "SCRIPT_DIR=%~dp0"
set "PYTHONW="

for /f "delims=" %%i in ('where pythonw.exe 2^>nul') do (
    set "PYTHONW=%%i"
    goto :found
)

for /d %%d in ("%LOCALAPPDATA%\Programs\Python\Python3*") do (
    if exist "%%d\pythonw.exe" (
        set "PYTHONW=%%d\pythonw.exe"
        goto :found
    )
)

echo pythonw.exe not found. Please install Python for Windows first.
pause
exit /b 1

:found
start "" "%PYTHONW%" "%SCRIPT_DIR%agy_quick_quota.pyw"
