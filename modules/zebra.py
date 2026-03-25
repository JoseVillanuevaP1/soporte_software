import os
import shutil
import ctypes
from PyQt5.QtWidgets import QMessageBox
from utils.downloader import download_and_run, CACHE_DIR
from utils.logger import log


def _get_scripts_source_dir():
    """Ruta a los scripts .bat / .ps1 / .vbs de Zebra (siempre locales, son muy ligeros)."""
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "zebra_scripts")


def run(parent=None):
    # 0. Verificación de privilegios
    if not ctypes.windll.shell32.IsUserAnAdmin():
        QMessageBox.critical(
            parent,
            "Error de Permisos",
            "Se requieren permisos de Administrador para instalar los componentes de Zebra."
        )
        return

    # Rutas de destino
    zebra_dest_path = r"C:\Program Files (x86)\Zebra Technologies\Zebra Browser Print"
    startup_path    = os.path.join(
        os.environ["APPDATA"],
        r"Microsoft\Windows\Start Menu\Programs\Startup"
    )

    # 1. Descarga y ejecución de instaladores (secuencial, aguarda fin de cada uno)
    zebra_installers = [
        ("zsu.zip",     "Zebra Setup Utilities"),
        ("browser.zip", "Zebra Browser Print"),
    ]

    for exe_name, title in zebra_installers:
        log(f"Zebra → descargando/ejecutando {title}")
        success = download_and_run(parent, exe_name, title)
        if not success:
            log(f"Zebra → instalación interrumpida en: {title}")
            return  # No continuar si el técnico cancela

    try:
        # 2. Configuración de persistencia (scripts de mantenimiento, son locales y ligeros)
        scripts_source_dir = _get_scripts_source_dir()
        os.makedirs(zebra_dest_path, exist_ok=True)

        archivos_mantenimiento = [
            "browserprint.bat",
            "mantener_zebra_browserprint.ps1"
        ]
        for f in archivos_mantenimiento:
            src = os.path.join(scripts_source_dir, f)
            if os.path.exists(src):
                shutil.copy2(src, os.path.join(zebra_dest_path, f))
                log(f"Zebra → copiado {f} → {zebra_dest_path}")

        # 3. Configuración de Auto-inicio (VBScript)
        vbs_name = "RunBrowserPrintMonitor.vbs"
        vbs_src  = os.path.join(scripts_source_dir, vbs_name)

        if os.path.exists(vbs_src):
            vbs_dest = os.path.join(startup_path, vbs_name)
            shutil.copy2(vbs_src, vbs_dest)
            log(f"Zebra → VBS copiado al Startup: {vbs_dest}")
            try:
                os.startfile(vbs_dest)
            except Exception as e:
                log(f"Zebra → No se pudo iniciar el VBS automáticamente: {e}")

        QMessageBox.information(
            parent,
            "Zebra",
            "Instaladores ejecutados y configuración de auto-inicio completada correctamente."
        )

    except Exception as e:
        log(f"Error en configuración post-Zebra: {e}")
        QMessageBox.critical(parent, "Error", f"No se pudo completar la configuración:\n{e}")