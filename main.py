import sys
import time
import ctypes
from PyQt5.QtWidgets import (
    QApplication,
    QWidget,
    QGridLayout,
    QLabel,
    QMessageBox,
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QIcon, QPixmap

# --- LÍNEA AÑADIDA PARA CARGAR RECURSOS ---
import recursos_rc

from ui.tile_button import TileButton
from ui.splash import Splash
from utils.downloader import clear_cache
from utils.updater import check_for_updates


# =========================
# 2. VENTANA TICKETERA
# =========================
class TicketeraMenu(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("SOPORTE - TICKETERA")
        self.setWindowIcon(QIcon(":/icono.ico"))

        self.setFixedSize(450, 350)
        self.setStyleSheet("background-color:#8c0000;")

        layout = QGridLayout()
        layout.setSpacing(15)

        title = QLabel("TICKETERA")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet(
            "color:white; font-size:18px; font-weight:bold; margin-bottom: 10px;"
        )
        layout.addWidget(title, 0, 0, 1, 2)

        btn_xprinter = TileButton(":/assets/bot4.png")
        btn_epson_ii = TileButton(":/assets/bot5.png")
        btn_epson_iii = TileButton(":/assets/bot6.png")

        btn_xprinter.clicked.connect(self.run_xprinter)
        btn_epson_ii.clicked.connect(self.run_epson_ii)
        btn_epson_iii.clicked.connect(self.run_epson_iii)

        layout.addWidget(btn_xprinter, 1, 0, 1, 2, alignment=Qt.AlignCenter)
        layout.addWidget(btn_epson_ii, 2, 0)
        layout.addWidget(btn_epson_iii, 2, 1)

        self.setLayout(layout)

    def run_xprinter(self):
        from modules import ticketera
        ticketera.run_xprinter(self)

    def run_epson_ii(self):
        from modules import ticketera
        ticketera.run_epson_ii(self)

    def run_epson_iii(self):
        from modules import ticketera
        ticketera.run_epson_iii(self)


# =========================
# 3. DASHBOARD PRINCIPAL (CORREGIDO)
# =========================
class Main(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("SOPORTE SHALOM")
        self.setWindowIcon(QIcon(":/icono.ico"))

        self.setFixedSize(620, 480) # Aumenté un poco el alto para el logo
        self.setStyleSheet("background-color:#8c0000;")

        layout = QGridLayout()
        layout.setSpacing(20)
        layout.setContentsMargins(25, 15, 25, 25)

        # --- SECCIÓN DEL LOGO ---
        self.logo_label = QLabel()
        # IMPORTANTE: Reemplaza ":/assets/logo.png" por el nombre exacto que pusiste en tu .qrc
        pixmap = QPixmap(":/assets/logo_soporte.png") 
        
        if not pixmap.isNull():
            # Redimensionar el logo para que quepa bien arriba (Ancho 400px, Alto ajustable)
            self.logo_label.setPixmap(pixmap.scaled(330, 210, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        else:
            # Si la imagen no carga, ponemos un texto de respaldo para que no quede vacío
            self.logo_label.setText("SOPORTE")
            self.logo_label.setStyleSheet("color:white; font-size:26px; font-weight:bold;")
            
        self.logo_label.setAlignment(Qt.AlignCenter)
        self.logo_label.setContentsMargins(0, 10, 0, 10)
        # Añadir al layout ocupando las 3 columnas superiores
        layout.addWidget(self.logo_label, 0, 0, 1, 3)

        # --- BOTONES ---
        self.btn_zebra = TileButton(":/assets/bot1.png")
        self.btn_ticketera = TileButton(":/assets/bot3.png")
        self.btn_pinpad = TileButton(":/assets/bot2.png")

        self.btn_full = TileButton(":/assets/bot7.png")
        self.btn_mac = TileButton(":/assets/bot8.png")
        self.btn_cleanup = TileButton(":/assets/bot9.png")

        # Conexiones
        self.btn_zebra.clicked.connect(self.open_zebra)
        self.btn_pinpad.clicked.connect(self.open_pinpad)
        self.btn_ticketera.clicked.connect(self.open_ticketera)
        self.btn_full.clicked.connect(self.run_full_install)
        self.btn_mac.clicked.connect(self.open_mac)
        self.btn_cleanup.clicked.connect(self.open_cleanup)

        # Posicionamiento en la grilla (Fila, Columna)
        layout.addWidget(self.btn_zebra, 1, 0)
        layout.addWidget(self.btn_ticketera, 1, 1)
        layout.addWidget(self.btn_pinpad, 1, 2)

        layout.addWidget(self.btn_full, 2, 0)
        layout.addWidget(self.btn_mac, 2, 1)
        layout.addWidget(self.btn_cleanup, 2, 2)

        self.setLayout(layout)

    def open_zebra(self):
        from modules import zebra
        zebra.run(self)

    def open_pinpad(self):
        from modules import pinpad
        pinpad.run(self)

    def open_ticketera(self):
        if not hasattr(self, "ticketera_window"):
            self.ticketera_window = TicketeraMenu()
        self.ticketera_window.show()
        self.ticketera_window.raise_()
        self.ticketera_window.activateWindow()

    def open_mac(self):
        from modules import mac_address
        if not hasattr(self, "mac_window"):
            self.mac_window = mac_address.MacWindow()
        self.mac_window.show()
        self.mac_window.raise_()
        self.mac_window.activateWindow()

    def open_cleanup(self):
        from modules import maintenance
        maintenance.run(self)

    def clear_driver_cache(self):
        """Elimina los drivers descargados en caché (útil para forzar re-descarga)."""
        reply = QMessageBox.question(
            self,
            "Limpiar Caché de Drivers",
            "¿Desea eliminar todos los archivos de drivers descargados?\n"
            "Serán descargados nuevamente la próxima vez que se necesiten.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if reply == QMessageBox.Yes:
            clear_cache()
            QMessageBox.information(self, "Caché limpiada", "Caché de drivers eliminada correctamente.")

    def run_full_install(self):
        from modules import barcode
        barcode.run(self)


# =========================
# 4. VERIFICACIÓN DE ADMIN Y EJECUCIÓN
# =========================
def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

if __name__ == "__main__":
    if not is_admin():
        ctypes.windll.shell32.ShellExecuteW(
            None, "runas",
            sys.executable,
            " ".join(sys.argv),
            None, 1
        )
        sys.exit(0)

    app = QApplication(sys.argv)
    
    myappid = 'shalom.soporte.qrinstaller.1.0' 
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)

    splash = Splash()
    splash.close()

    check_for_updates()

    window = Main()
    window.show()

    sys.exit(app.exec_())