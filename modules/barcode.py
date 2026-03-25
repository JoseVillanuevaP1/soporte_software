from utils.downloader import download_and_run
from utils.logger import log


def run(parent=None):
    """
    Instalación completa Barcode:
    Descarga y ejecuta los tres instaladores necesarios en secuencia.
    Cada uno espera a que el técnico finalice la instalación manual
    antes de pasar al siguiente.
    """
    installers = [
        ("barcode.zip", "Driver Barcode"),
        ("zsu.zip",     "Zebra Setup Utilities"),
        ("browser.zip", "Zebra Browser Print"),
    ]

    for exe_name, title in installers:
        log(f"Barcode → iniciando {title}")
        success = download_and_run(parent, exe_name, title)
        if not success:
            log(f"Barcode → instalación interrumpida en: {title}")
            return  # Detenemos la cadena si alguno falla o es cancelado
