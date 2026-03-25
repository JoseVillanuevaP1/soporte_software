import subprocess

from PyQt5.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QTextEdit,
    QPushButton,
    QMessageBox,
    QApplication
)
from PyQt5.QtCore import Qt


STYLESHEET = """
QWidget {
    background-color: #1e1e1e;
    color: white;
}
QTextEdit {
    background-color: #2d2d2d;
    color: #00ff00;          /* VERDE TERMINAL */
    font-family: Consolas, Monospace;
    font-size: 14px;
    border: 1px solid #444;
}
QPushButton {
    background-color: #b71c1c;
    color: white;
    border: none;
    padding: 10px;
    border-radius: 4px;
    font-weight: bold;
}
QPushButton:hover {
    background-color: #ff4d4d;
}
"""


class MacWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("MAC / IP")
        self.setFixedSize(520, 420)
        self.setStyleSheet(STYLESHEET)

        layout = QVBoxLayout()
        layout.setSpacing(10)

        title = QLabel("📋 Direcciones MAC Detectadas")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet(
            "font-size:18px; font-weight:bold; color:#ff4d4d;"
        )

        info = QLabel("Copie la dirección MAC física (Physical Address):")
        info.setStyleSheet("color:#ccc;")

        self.text_area = QTextEdit()
        self.text_area.setReadOnly(True)

        btn_refresh = QPushButton("🔄 Obtener MAC / IP")
        btn_copy = QPushButton("📋 Copiar al Portapapeles")

        btn_refresh.clicked.connect(self.get_mac)
        btn_copy.clicked.connect(self.copy_to_clipboard)

        layout.addWidget(title)
        layout.addWidget(info)
        layout.addWidget(self.text_area)
        layout.addWidget(btn_refresh)
        layout.addWidget(btn_copy)

        self.setLayout(layout)

        # Ejecutar automáticamente al abrir
        self.get_mac()

    def get_mac(self):
        try:
            si = subprocess.STARTUPINFO()
            si.dwFlags |= subprocess.STARTF_USESHOWWINDOW

            result = subprocess.run(
                ["getmac", "/v", "/fo", "list"],
                capture_output=True,
                text=True,
                shell=True,
                startupinfo=si
            )

            raw_output = result.stdout.strip()
            if not raw_output:
                raise Exception("No se obtuvo información de red.")

            filtered_blocks = []
            block = []

            keywords = ["Ethernet", "Wi-Fi", "Wireless", "Inalámbrica", "Gigabit"]

            for line in raw_output.splitlines():
                if line.strip() == "":
                    if block:
                        text = "\n".join(block)
                        if any(k in text for k in keywords) and "Bluetooth" not in text:
                            filtered_blocks.append(text)
                        block = []
                else:
                    block.append(line)

            if block:
                text = "\n".join(block)
                if any(k in text for k in keywords) and "Bluetooth" not in text:
                    filtered_blocks.append(text)

            output = "\n---------------------------------\n".join(filtered_blocks)
            if not output:
                output = raw_output

            self.text_area.setText(output)

        except Exception as e:
            QMessageBox.critical(
                self,
                "Error",
                f"No se pudo obtener la MAC:\n{str(e)}"
            )

    def copy_to_clipboard(self):
        QApplication.clipboard().setText(
            self.text_area.toPlainText()
        )

        QMessageBox.information(
            self,
            "Copiado",
            "✅ Información copiada al portapapeles"
        )
