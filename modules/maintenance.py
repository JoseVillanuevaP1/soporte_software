import os
import subprocess
import ctypes
from PyQt5.QtWidgets import QProgressDialog, QMessageBox, QApplication
from PyQt5.QtCore import Qt
from utils.logger import log

# =================================================
# UTILIDAD POWERSHELL (CORREGIDA PARA 64 BITS)
# =================================================
def ps(cmd):
    """
    Ejecuta comandos de PowerShell asegurando que use la arquitectura
    correcta para ver drivers y puertos de 64 bits.
    """
    # Usar Sysnative para evitar que Python 32-bit sea redirigido a System32 limitado
    powershell_path = "powershell.exe"
    if os.path.exists("C:\\Windows\\Sysnative"):
        powershell_path = "C:\\Windows\\Sysnative\\WindowsPowerShell\\v1.0\\powershell.exe"
    
    return subprocess.run(
        [powershell_path, "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", cmd],
        capture_output=True,
        text=True,
        creationflags=subprocess.CREATE_NO_WINDOW
    )

# =================================================
# ACTUALIZAR BARRA DE PROGRESO
# =================================================
def update(dialog, percent, text):
    dialog.setValue(percent)
    dialog.setLabelText(text)
    QApplication.processEvents()

# =================================================
# MÓDULO DE DESCARTES AUTOMÁTICOS
# =================================================
def run(parent=None):
    # 0. VERIFICACIÓN DE ADMINISTRADOR (Doble chequeo)
    if not ctypes.windll.shell32.IsUserAnAdmin():
        log("ERROR: Intento de ejecución sin permisos de administrador.")
        QMessageBox.critical(parent, "Error de Permisos", "Este módulo requiere privilegios de Administrador para modificar servicios y drivers.")
        return

    dialog = QProgressDialog("Preparando mantenimiento...", None, 0, 100, parent)
    dialog.setWindowTitle("Descartes automáticos")
    dialog.setWindowModality(Qt.WindowModal)
    dialog.setMinimumDuration(0)
    
    # 🎨 ESTILO VISUAL (Basado en tu diseño de Shalom)
    dialog.setStyleSheet("""
        QLabel { color: white; font-weight: bold; font-size: 12px; }
        QProgressBar { text-align: center; font-weight: bold; }
    """)
    dialog.show()

    log("=== INICIANDO MANTENIMIENTO DE IMPRESIÓN ===")

    # -------------------------------------------------
    # 1️⃣ LIMPIAR IMPRESORAS DUPLICADAS / ERRÓNEAS
    # -------------------------------------------------
    update(dialog, 20, "Eliminando impresoras duplicadas o desconectadas...")
    
    ps("""
        $impresorasABorrar = Get-Printer | Where-Object { 
            $_.Name -match 'Copy' -or 
            $_.Name -match 'copia' -or
            $_.PrinterStatus -eq 'Offline'
        }
        foreach ($p in $impresorasABorrar) {
            Remove-Printer -Name $p.Name -Confirm:$false -ErrorAction SilentlyContinue
        }
    """)
    log("Limpieza de impresoras duplicadas completada.")

    # -------------------------------------------------
    # 2️⃣ LIMPIAR PUERTOS FANTASMA (Solo los no vinculados)
    # -------------------------------------------------
    update(dialog, 40, "Eliminando puertos fantasma (USB/WSD)...")
    
    # Solo borramos puertos que no tienen ninguna impresora asignada actualmente
    ps("""
        $puertosEnUso = (Get-Printer).PortName
        Get-PrinterPort | Where-Object { 
            ($_.Name -match 'USB' -or $_.Name -match 'WSD') -and 
            $puertosEnUso -notcontains $_.Name 
        } | ForEach-Object {
            Remove-PrinterPort -Name $_.Name -ErrorAction SilentlyContinue
        }
    """)
    log("Limpieza de puertos innecesarios completada.")

    # -------------------------------------------------
    # 3️⃣ REINICIAR COLA (SPOOLER) Y LIMPIAR CACHÉ
    # -------------------------------------------------
    update(dialog, 60, "Reiniciando cola de impresión...")
    
    ps("""
        Stop-Service -Name Spooler -Force
        $path = "$env:SystemRoot\System32\spool\PRINTERS\*"
        Get-ChildItem $path | Remove-Item -Force -Recurse -ErrorAction SilentlyContinue
        Start-Sleep -Seconds 1
        Start-Service -Name Spooler
    """)
    log("Servicio Spooler reiniciado y caché vaciada.")

    # -------------------------------------------------
    # 4️⃣ DETECTAR IMPRESORA INSTALADA
    # -------------------------------------------------
    update(dialog, 80, "Detectando impresora instalada...")
    
    printers_output = ps("Get-Printer | Select-Object -ExpandProperty Name").stdout
    printer_type = None

    if "ZDesigner" in printers_output or "Zebra" in printers_output:
        printer_type = "Zebra"
    elif "BARCODE" in printers_output or "Barcode" in printers_output:
        printer_type = "Barcode"

    # -------------------------------------------------
    # 5️⃣ DIAGNÓSTICO FINAL SI NO HAY IMPRESORA
    # -------------------------------------------------
    if not printer_type:
        update(dialog, 90, "Verificando hardware USB...")
        
        # Verificar si el hardware está conectado aunque no tenga driver
        usb_devices = ps("""
            Get-PnpDevice -Status OK | Where-Object { 
                $_.Class -eq 'USB' -or $_.FriendlyName -match 'Zebra|Barcode|Print' 
            }
        """).stdout

        update(dialog, 100, "Finalizando...")
        dialog.close()

        if not usb_devices.strip():
            QMessageBox.warning(parent, "Impresora no detectada", 
                                "No se detecta hardware conectado.\n\n"
                                "✔ Verifique cable USB y encendido.")
            log("Resultado: Sin conexión física detectada.")
        else:
            QMessageBox.warning(parent, "Driver no instalado", 
                                "Se detecta el dispositivo conectado,\n"
                                "pero el DRIVER no está instalado.")
            log("Resultado: Hardware OK, falta Driver.")
        return

    # -------------------------------------------------
    # 6️⃣ ÉXITO
    # -------------------------------------------------
    update(dialog, 100, "Mantenimiento finalizado.")
    dialog.close()

    log(f"Mantenimiento exitoso. Detectada: {printer_type}")
    QMessageBox.information(parent, "Completado", 
                            f"Mantenimiento de impresión realizado.\n"
                            f"Impresora operativa: {printer_type}")
