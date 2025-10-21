from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QListWidget

from app.core.history import HistoryStore


class HistoryView(QWidget):
    def __init__(self, store: HistoryStore) -> None:
        super().__init__()
        self._store = store
        layout = QVBoxLayout(self)
        header = QLabel("Historique des exécutions")
        header.setStyleSheet("font-size: 18px; font-weight: 600;")
        layout.addWidget(header)
        self.list_runs = QListWidget()
        layout.addWidget(self.list_runs, 1)
        self.refresh()

    def refresh(self) -> None:
        self.list_runs.clear()
        for r in self._store.list_runs():
            self.list_runs.addItem(
                f"{r['timestamp']} | {r['plugin_name']} | {len(r['input_files'])} fichier(s)"
            )


