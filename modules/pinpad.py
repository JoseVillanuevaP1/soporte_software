import webbrowser
from PyQt5.QtWidgets import QMessageBox
from utils.logger import log

PINPAD_URL = "https://drive.google.com/drive/u/0/folders/1FqztqvyrWYibcdTZKOc4tRTbwfBHUtXQ"

def run(parent=None):
    try:
        log("Pinpad → abriendo enlace de Drive")

        webbrowser.open(PINPAD_URL)

        QMessageBox.information(
            parent,
            "Pinpad",
            "Descarga del Pinpad abierta en el navegador."
        )

    except Exception as e:
        QMessageBox.critical(
            parent,
            "Error Pinpad",
            f"No se pudo abrir el enlace:\n{e}"
        )
        log(f"Error Pinpad: {e}")
