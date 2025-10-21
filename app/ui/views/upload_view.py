from pathlib import Path
from typing import List

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QPushButton,
    QListWidget,
    QFileDialog,
)


class UploadView(QWidget):
    filesSelected = Signal(list)

    def __init__(self) -> None:
        super().__init__()
        layout = QVBoxLayout(self)

        header = QLabel("Importer des fichiers XLS/XLSX")
        header.setStyleSheet("font-size: 18px; font-weight: 600;")
        layout.addWidget(header)

        self.btn_select = QPushButton("Choisir des fichiers…")
        self.btn_select.clicked.connect(self._on_select_files)
        layout.addWidget(self.btn_select)

        self.list_files = QListWidget()
        layout.addWidget(self.list_files, 1)

    def _on_select_files(self) -> None:
        paths, _ = QFileDialog.getOpenFileNames(
            self,
            "Sélectionnez des fichiers",
            str(Path.home()),
            "Feuilles Excel (*.xls *.xlsx)",
        )
        files = [Path(p) for p in paths]
        self.list_files.clear()
        for p in files:
            self.list_files.addItem(str(p))
        if files:
            self.filesSelected.emit(files)  # type: ignore[arg-type]


