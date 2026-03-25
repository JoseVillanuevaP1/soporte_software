import os
import sys
import json
import urllib.request
import subprocess
from PyQt5.QtWidgets import QMessageBox, QProgressDialog, QApplication
from PyQt5.QtCore import Qt
from utils.logger import log

CURRENT_VERSION = "1.0.0"
VERSION_URL = "https://qafileserver.shalomcontrol.com/files/app/version.json"

def check_for_updates(parent=None):
    """Verifica silenciosamente si hay actualización. Si la hay, pregunta al usuario."""
    # Solo verificar si estamos empaquetados como ejecutable final (PyInstaller)
    if not getattr(sys, 'frozen', False):
        log("Entorno de desarrollo: Saltando auto-actualización.")
        return

    try:
        log("Buscando actualizaciones en el servidor...")
        req = urllib.request.Request(VERSION_URL, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=4) as response:
            data = json.loads(response.read().decode('utf-8'))
            
        latest_version = data.get("version", CURRENT_VERSION)
        download_url = data.get("url", "")
        notes = data.get("notes", "Nuevas mejoras de rendimiento y estabilidad.")

        if latest_version != CURRENT_VERSION and download_url:
            log(f"Actualización detectada: {latest_version}")
            reply = QMessageBox.question(
                parent, 
                "Actualización Disponible", 
                f"Soporte Shalom v{latest_version} se encuentra disponible.\n\n"
                f"Notas de la versión:\n{notes}\n\n"
                f"¿Desea actualizar y reiniciar la aplicación ahora?",
                QMessageBox.Yes | QMessageBox.No, QMessageBox.Yes
            )
            
            if reply == QMessageBox.Yes:
                _download_and_apply_update(download_url, parent)
                
    except Exception as e:
        log(f"Fallo al verificar actualizaciones (sin conexión o servidor caído). Detalle: {e}")

def _download_and_apply_update(url, parent):
    executable = sys.executable
    new_executable = executable + ".new"
    
    # El archivo origin.bat estará en la misma carpeta que el exe
    app_dir = os.path.dirname(executable)
    updater_bat = os.path.join(app_dir, "actualizar.bat")

    progress = QProgressDialog("Descargando versión más reciente...", "Cancelar", 0, 100, parent)
    progress.setWindowTitle("Actualizando Soporte Over")
    progress.setWindowModality(Qt.WindowModal)
    progress.setAutoClose(True)
    # Estilo oscuro
    progress.setStyleSheet("""
        QLabel { font-weight: bold; font-size: 13px; }
        QProgressBar { border: 1px solid #8c0000; border-radius: 3px; text-align: center; }
        QProgressBar::chunk { background-color: #8c0000; }
    """)
    progress.setValue(0)
    progress.show()

    canceled = [False]
    def on_cancel():
        canceled[0] = True

    progress.canceled.connect(on_cancel)

    def reporthook(block_num, block_size, total_size):
        if canceled[0]:
            raise InterruptedError("Cancelado por el usuario.")
        if total_size > 0:
            percent = int(block_num * block_size * 100 / total_size)
            progress.setValue(min(percent, 100))
            QApplication.processEvents()

    try:
        urllib.request.urlretrieve(url, new_executable, reporthook=reporthook)
        progress.setValue(100)
        
        # Crear script BAT para reemplazar el ejecutable en caliente
        exe_name = os.path.basename(executable)
        bat_content = f"""@echo off
timeout /t 2 /nobreak >nul
del "{exe_name}"
ren "{os.path.basename(new_executable)}" "{exe_name}"
start "" "{exe_name}"
del "%~f0"
"""
        with open(updater_bat, "w") as f:
            f.write(bat_content)
            
        # Ejecutar el BAT silenciosamente de fondo y cerrar nuestra Python App
        subprocess.Popen([updater_bat], shell=True, cwd=app_dir, creationflags=subprocess.CREATE_NO_WINDOW)
        sys.exit(0)
        
    except InterruptedError:
        progress.close()
        log("Actualización cancelada.")
        if os.path.exists(new_executable):
            os.remove(new_executable)
            
    except Exception as e:
        progress.close()
        log(f"Error descargando actualización: {e}")
        QMessageBox.critical(parent, "Error de Actualización", f"No se pudo descargar el nuevo ejecutable:\n{e}\n\nVerifique la red.")
        if os.path.exists(new_executable):
            os.remove(new_executable)
