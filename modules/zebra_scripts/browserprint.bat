@echo off
setlocal enabledelayedexpansion

REM ====== Rutas candidatas conocidas ======
set "CAND1=%ProgramFiles(x86)%\Zebra Technologies\Browser Print\BrowserPrint.exe"
set "CAND2=%ProgramFiles%\Zebra Technologies\Browser Print\BrowserPrint.exe"
set "CAND3=%ProgramFiles(x86)%\Zebra Technologies\Zebra Browser Print\BrowserPrint.exe"
set "CAND4=%ProgramFiles%\Zebra Technologies\Zebra Browser Print\BrowserPrint.exe"

REM (Opcional) Log para diagnósticos
set "LOG=%ProgramData%\BrowserPrintMonitor\monitor.log"
if not exist "%ProgramData%\BrowserPrintMonitor" mkdir "%ProgramData%\BrowserPrintMonitor"

:loop
REM ¿Ya está corriendo?
tasklist /FI "IMAGENAME eq BrowserPrint.exe" 2>NUL | find /I "BrowserPrint.exe" >NUL
if errorlevel 1 (
    set "FOUND="

    REM 1) Rutas conocidas
    for %%F in ("%CAND1%" "%CAND2%" "%CAND3%" "%CAND4%") do (
        if exist "%%~F" (
            set "FOUND=%%~F"
            goto :start_it
        )
    )

    REM 2) Buscar en Program Files (x86)
    for /f "delims=" %%P in ('where /r "%ProgramFiles(x86)%" BrowserPrint.exe 2^>nul') do (
        set "FOUND=%%P"
        goto :start_it
    )

    REM 3) Buscar en Program Files
    for /f "delims=" %%P in ('where /r "%ProgramFiles%" BrowserPrint.exe 2^>nul') do (
        set "FOUND=%%P"
        goto :start_it
    )

    echo [%date% %time%] WARN: No se encontró BrowserPrint.exe.>>"%LOG%"
    goto :after
)

:after
timeout /t 10 >nul
goto :loop

:start_it
echo [%date% %time%] INFO: Iniciando BrowserPrint: !FOUND!>>"%LOG%"
start "" "!FOUND!"
goto :after
