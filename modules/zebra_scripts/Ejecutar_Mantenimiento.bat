@echo off
color 0B
title Iniciando Mantenimiento Shalom...

:: 1. Auto-Elevacion a Administrador
net session >nul 2>&1
if %errorLevel% neq 0 (
    echo Solicitando permisos de Administrador...
    powershell -Command "Start-Process '%~f0' -Verb RunAs"
    exit /b
)

:: 2. Ejecutar el script PS1 en la misma ruta
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File "mantenimiento_standalone.ps1"
