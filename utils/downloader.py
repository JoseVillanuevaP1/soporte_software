import os
import urllib.request
import tempfile
import zipfile
from PyQt5.QtWidgets import QProgressDialog, QMessageBox, QApplication
from PyQt5.QtCore import Qt
from utils.logger import log

# ==========================================================
# SERVIDOR DE INSTALADORES
# ==========================================================
BASE_URL = "https://qafileserver.shalomcontrol.com/files/installers/"

# Caché local: se usa TEMP del sistema para no saturar disco
CACHE_DIR = os.path.join(tempfile.gettempdir(), "QR_Drivers_Cache")


def _ensure_cache_dir():
    """Crea el directorio de caché si aún no existe."""
    os.makedirs(CACHE_DIR, exist_ok=True)


def download_and_run(parent, file_name: str, title: str) -> bool:
    """
    Descarga un instalador desde el servidor si no existe en caché.
    Si el archivo es .zip, lo descomprime y busca el .exe internamente.
    Luego lo ejecuta.
    """
    _ensure_cache_dir()
    local_path = os.path.join(CACHE_DIR, file_name)
    url = BASE_URL + file_name

    # Si no está en caché, descargar con progreso
    if not os.path.exists(local_path):
        log(f"Descargando '{file_name}' desde {url}")

        progress = QProgressDialog(
            f"Descargando {title}...", "Cancelar", 0, 100, parent
        )
        progress.setWindowTitle("Descarga en progreso")
        progress.setWindowModality(Qt.WindowModal)
        progress.setMinimumDuration(0)
        progress.setAutoClose(True)
        progress.setStyleSheet("""
            QLabel { color: #333; font-weight: bold; font-size: 12px; }
            QProgressBar {
                text-align: center;
                font-weight: bold;
                border: 1px solid #8c0000;
                border-radius: 4px;
            }
            QProgressBar::chunk { background-color: #8c0000; }
        """)
        progress.setValue(0)
        QApplication.processEvents()

        cancelled = [False]

        def on_cancel():
            cancelled[0] = True

        progress.canceled.connect(on_cancel)

        try:
            def _reporthook(block_num, block_size, total_size):
                if cancelled[0]:
                    raise InterruptedError("Descarga cancelada por el usuario.")
                if total_size > 0:
                    percent = int(block_num * block_size * 100 / total_size)
                    progress.setValue(min(percent, 100))
                    QApplication.processEvents()

            urllib.request.urlretrieve(url, local_path, reporthook=_reporthook)
            progress.setValue(100)
            QApplication.processEvents()
            log(f"'{file_name}' descargado correctamente en {local_path}")

        except InterruptedError:
            progress.close()
            if os.path.exists(local_path):
                os.remove(local_path)
            log(f"Descarga de '{file_name}' cancelada por el usuario.")
            QMessageBox.information(parent, "Cancelado", f"La descarga de {title} fue cancelada.")
            return False

        except Exception as e:
            progress.close()
            if os.path.exists(local_path):
                os.remove(local_path)
            log(f"Error al descargar '{file_name}': {e}")
            QMessageBox.critical(
                parent,
                "Error de Descarga",
                f"No se pudo descargar {title}:\n{e}\n\n"
                f"Verifique la conexión o contacte con soporte."
            )
            return False

        progress.close()

    else:
        log(f"'{file_name}' encontrado en caché: {local_path}")

    # ===== SOPORTE DE COMPRESIÓN (.ZIP) =====
    target_exe = local_path

    if file_name.lower().endswith(".zip"):
        extract_dir = os.path.join(CACHE_DIR, file_name + "_extracted")
        if not os.path.exists(extract_dir):
            log(f"Extrayendo '{file_name}' en caché...")
            try:
                with zipfile.ZipFile(local_path, 'r') as zf:
                    zf.extractall(extract_dir)
            except Exception as e:
                log(f"Error extrayendo ZIP '{file_name}': {e}")
                QMessageBox.critical(parent, "Error ZIP", f"No se pudo extraer el archivo:\n{e}")
                return False
        
        # Buscar el .exe dentro de la extracción
        found = False
        for root, dirs, files in os.walk(extract_dir):
            for f in files:
                if f.lower().endswith(".exe"):
                    target_exe = os.path.join(root, f)
                    found = True
                    break
            if found:
                break
                
        if not found:
            log(f"No se encontró ningún .exe dentro de '{file_name}'")
            QMessageBox.warning(parent, "Advertencia", "No se encontró ningún archivo instalador (.exe) dentro del ZIP descargado.")
            return False

    # Ejecutar el instalador final
    try:
        import subprocess
        log(f"Ejecutando: {target_exe}")
        subprocess.run([target_exe], shell=False, check=True)
        log(f"'{file_name}' ejecutado correctamente.")
        return True
    except subprocess.CalledProcessError:
        QMessageBox.warning(
            parent,
            "Instalación no completada",
            f"{title} no finalizó correctamente o fue cancelado por el usuario."
        )
        return False
    except Exception as e:
        log(f"Error al ejecutar '{target_exe}': {e}")
        QMessageBox.critical(parent, "Error de Ejecución", f"No se pudo ejecutar {title}:\n{e}")
        return False


def clear_cache():
    """Elimina todos los instaladores descargados del directorio de caché."""
    import shutil
    if os.path.exists(CACHE_DIR):
        shutil.rmtree(CACHE_DIR)
        log("Caché de instaladores eliminada.")
