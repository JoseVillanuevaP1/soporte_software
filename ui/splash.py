from PyQt5.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QProgressBar
)
from PyQt5.QtCore import Qt


class Splash(QWidget):
    def __init__(self):
        super().__init__()
        self.setFixedSize(350, 80)
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setStyleSheet(
            "background-color: #f0f0f0; "
            "border-radius: 5px; "
            "border: 1px solid #ccc;"
        )

        layout = QVBoxLayout()
        layout.setContentsMargins(20, 20, 20, 20)
        
        label = QLabel("Cargando sistema...")
        label.setAlignment(Qt.AlignCenter)
        label.setStyleSheet(
            "color: #333; font-size: 12px; border: none;"
        )

        self.bar = QProgressBar()
        self.bar.setRange(0, 100)
        self.bar.setFixedHeight(8)
        self.bar.setTextVisible(False)
        self.bar.setStyleSheet("""
            QProgressBar {
                background-color: #e0e0e0;
                border-radius: 4px;
                border: none;
            }
            QProgressBar::chunk {
                background-color: #8c0000; 
                border-radius: 4px;
            }
        """)

        layout.addWidget(label)
        layout.addWidget(self.bar)
        self.setLayout(layout)

    def progress(self, value):
        self.bar.setValue(value)
