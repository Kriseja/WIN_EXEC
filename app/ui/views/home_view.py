from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel


class HomeView(QWidget):
    def __init__(self) -> None:
        super().__init__()
        layout = QVBoxLayout(self)
        title = QLabel("WinExec")
        subtitle = QLabel(
            "Traitement de fichiers XLS par plugins depuis une clé USB."
        )
        title.setStyleSheet("font-size: 28px; font-weight: 700;")
        subtitle.setStyleSheet("font-size: 14px; color: #555;")
        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addStretch(1)


