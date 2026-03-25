#Requires -RunAsAdministrator
[CmdletBinding()]
param()

$Host.UI.RawUI.WindowTitle = "Soporte Shalom - Mantenimiento de Impresión"

Write-Host "=======================================================" -ForegroundColor Cyan
Write-Host "   INICIANDO MANTENIMIENTO DE IMPRESIÓN (SHALOM)" -ForegroundColor Cyan
Write-Host "=======================================================" -ForegroundColor Cyan
Write-Host ""

# 1. Limpiar impresoras duplicadas
Write-Host "[1/3] Eliminando impresoras duplicadas o desconectadas..." -ForegroundColor Yellow
$impresorasABorrar = Get-Printer | Where-Object { 
    $_.Name -match 'Copy' -or 
    $_.Name -match 'copia' -or
    $_.PrinterStatus -eq 'Offline'
}
foreach ($p in $impresorasABorrar) {
    Write-Host "  -> Removiendo: $($p.Name)" -ForegroundColor Gray
    Remove-Printer -Name $p.Name -Confirm:$false -ErrorAction SilentlyContinue
}

# 2. Limpiar puertos fantasma
Write-Host "[2/3] Eliminando puertos USB/WSD fantasma..." -ForegroundColor Yellow
$puertosEnUso = (Get-Printer).PortName
Get-PrinterPort | Where-Object { 
    ($_.Name -match 'USB' -or $_.Name -match 'WSD') -and 
    $puertosEnUso -notcontains $_.Name 
} | ForEach-Object {
    Write-Host "  -> Removiendo puerto: $($_.Name)" -ForegroundColor Gray
    Remove-PrinterPort -Name $_.Name -ErrorAction SilentlyContinue
}

# 3. Reiniciar Spooler y caché
Write-Host "[3/3] Reiniciando cola de impresión y vaciando caché..." -ForegroundColor Yellow
Stop-Service -Name Spooler -Force
Write-Host "  -> Spooler detenido. Vaciando carpeta PRINTERS..." -ForegroundColor Gray
$path = "$env:SystemRoot\System32\spool\PRINTERS\*"
Get-ChildItem $path -ErrorAction SilentlyContinue | Remove-Item -Force -Recurse -ErrorAction SilentlyContinue
Start-Sleep -Seconds 1
Start-Service -Name Spooler
Write-Host "  -> Spooler reiniciado." -ForegroundColor Gray

Write-Host ""
Write-Host "=======================================================" -ForegroundColor Green
Write-Host "      MANTENIMIENTO FINALIZADO CON ÉXITO" -ForegroundColor Green
Write-Host "=======================================================" -ForegroundColor Green
Write-Host ""
Write-Host "Presione cualquier tecla para salir..." -ForegroundColor White
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
