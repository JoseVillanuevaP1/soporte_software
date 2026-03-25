from PyQt5.QtWidgets import QPushButton, QVBoxLayout, QLabel
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPixmap

class TileButton(QPushButton):
    def __init__(self, icon_path): # Ya no recibe 'text'
        super().__init__()
        # Tamaño cuadrado
        self.setFixedSize(150, 150)
        self.setCursor(Qt.PointingHandCursor)

        # Layout para centrar la imagen
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0) # Sin márgenes para que la imagen luzca más
        
        # --- LA IMAGEN ---
        self.icon_label = QLabel()
        pixmap = QPixmap(icon_path)
        # Ajustamos la imagen a un tamaño mayor ya que no hay texto (ejemplo: 120x120)
        self.icon_label.setPixmap(pixmap.scaled(125, 125, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        self.icon_label.setAlignment(Qt.AlignCenter)
        self.icon_label.setStyleSheet("border: none; background: transparent;")

        layout.addWidget(self.icon_label)
        self.setLayout(layout)

        # --- ESTILO DEL BOTÓN ---
        self.setStyleSheet("""
            QPushButton {
                background-color: white;
                border-radius: 15px;
                border: 1px solid #ddd;
            }
            QPushButton:hover {
                background-color: #fcfcfc;
                border: 2px solid #8c0000;
            }
            QPushButton:pressed {
                background-color: #f0f0f0;
            }
        """)