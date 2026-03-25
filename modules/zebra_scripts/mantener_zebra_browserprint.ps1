# Mantener Zebra + BrowserPrint activo y apuntando a la impresora correcta
# Probado en Windows 10/11 con PowerShell 5+
# Ejecuta: powershell -ExecutionPolicy Bypass -File "ruta\mantener_zebra_browserprint.ps1"

$ErrorActionPreference = "SilentlyContinue"

# ---- CONFIG ----
$BrowserPrintPaths = @(
  "C:\Program Files (x86)\Zebra Technologies\Browser Print\BrowserPrint.exe",
  "C:\Program Files\Zebra Technologies\Browser Print\BrowserPrint.exe"
)
$CheckIntervalSeconds = 10

function Get-BrowserPrintPath {
  foreach ($p in $BrowserPrintPaths) {
    if (Test-Path $p) { return $p }
  }
  return $null
}

function Ensure-BrowserPrint-Running {
  $bp = Get-Process -Name "BrowserPrint" -ErrorAction SilentlyContinue
  if (-not $bp) {
    $bpPath = Get-BrowserPrintPath
    if ($bpPath) {
      Start-Process -FilePath $bpPath -WindowStyle Hidden | Out-Null
      Start-Sleep -Seconds 2
    }
  }
}

function Get-BestZebraPrinter {
  # Preferimos drivers Zebra/ZDesigner y nombres que contengan Zebra/ZDesigner.
  $printers = Get-Printer | Where-Object {
    ($_.DriverName -match 'ZDesigner|Zebra') -or ($_.Name -match 'ZDesigner|Zebra')
  }

  if (-not $printers) { return $null }

  # Ampliamos info con WMI para estado/WorkOffline
  $wmis = Get-CimInstance Win32_Printer | Where-Object {
    ($_.DriverName -match 'ZDesigner|Zebra') -or ($_.Name -match 'ZDesigner|Zebra')
  }

  # Unimos por nombre
  $merged = foreach ($p in $printers) {
    $w = $wmis | Where-Object { $_.Name -eq $p.Name } | Select-Object -First 1
    [PSCustomObject]@{
      Name         = $p.Name
      DriverName   = $p.DriverName
      PortName     = $p.PortName
      Default      = $p.Default
      WorkOffline  = if ($w) { $w.WorkOffline } else { $null }
      PrinterStatus= if ($w) { $w.PrinterStatus } else { $null } # 3=Idle, 4=Printing, 2=Error, etc.
    }
  }

  if (-not $merged) { return $null }

  # Heurística:
  # 1) No offline (WorkOffline -ne $true)
  # 2) Estado OK/Idle/Printing primero (PrinterStatus 3 o 4)
  # 3) Puerto USB con mayor número (USB00X -> X más alto)
  # 4) Si empatan, el que ya es predeterminado
  $scored = $merged | ForEach-Object {
    $usbnum = 0
    if ($_.PortName -match 'USB(\d+)') { $usbnum = [int]$matches[1] }
    $statusScore = 0
    if ($_.PrinterStatus -eq 3 -or $_.PrinterStatus -eq 4) { $statusScore = 1 }
    $offlineScore = if ($_.WorkOffline -eq $true) { 0 } else { 1 }
    $defaultScore = if ($_.Default -eq $true) { 1 } else { 0 }

    [PSCustomObject]@{
      Name=$_."Name"; DriverName=$_.DriverName; PortName=$_.PortName;
      Score= ($offlineScore*100) + ($statusScore*10) + $usbnum + ($defaultScore*5)
      WorkOffline=$_.WorkOffline; PrinterStatus=$_.PrinterStatus; Default=$_.Default
    }
  }

  $best = $scored | Sort-Object -Property Score -Descending | Select-Object -First 1
  return $best
}

function Ensure-DefaultPrinter($printerName) {
  if (-not $printerName) { return }
  $currentDefault = (Get-Printer | Where-Object { $_.Default -eq $true } | Select-Object -First 1)
  if (-not $currentDefault -or $currentDefault.Name -ne $printerName) {
    # Establecer como predeterminada
    $ci = Get-CimInstance Win32_Printer -Filter "Name='$printerName'"
    if ($ci) {
      $null = Invoke-CimMethod -InputObject $ci -MethodName SetDefaultPrinter
    }
  }
}

# --- Bucle principal ---
while ($true) {
  try {
    # 1) Asegurar Browser Print corriendo
    Ensure-BrowserPrint-Running

    # 2) Elegir la mejor Zebra disponible y ponerla como predeterminada
    $best = Get-BestZebraPrinter
    if ($best -and -not $best.WorkOffline) {
      Ensure-DefaultPrinter -printerName $best.Name
    }

  } catch {
    # Silenciar y seguir
  }

  Start-Sleep -Seconds $CheckIntervalSeconds
}
