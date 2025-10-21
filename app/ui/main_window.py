from pathlib import Path
from typing import List, Dict, Any

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QMainWindow,
    QWidget,
    QHBoxLayout,
    QVBoxLayout,
    QListWidget,
    QListWidgetItem,
    QStackedWidget,
    QLabel,
)

from app.ui.views.home_view import HomeView
from app.ui.views.upload_view import UploadView
from app.ui.views.plugins_view import PluginsView
from app.ui.views.history_view import HistoryView
from app.core.usb import find_removable_drives
from app.core.plugins import (
    discover_plugins_on_drive,
    discover_plugins_in_directory,
    execute_plugin,
)
from app.core.history import HistoryStore


class MainWindow(QMainWindow):
    inputFilesChanged = Signal()

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("WinExec - Traitement XLS depuis clé USB")
        self.resize(1200, 800)

        self.selected_input_files: List[Path] = []
        self.history_store = HistoryStore()

        container = QWidget(self)
        self.setCentralWidget(container)
        layout = QHBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)

        # Sidebar (Streamlit-like navigation)
        self.sidebar = QListWidget()
        self.sidebar.setFixedWidth(220)
        self.sidebar.setAlternatingRowColors(True)
        self.sidebar.setSelectionMode(QListWidget.SingleSelection)
        self.sidebar.itemSelectionChanged.connect(self._on_sidebar_changed)

        self._add_nav_item("Accueil")
        self._add_nav_item("Importer XLS")
        self._add_nav_item("Plugins USB")
        self._add_nav_item("Historique")

        # Views stack
        self.stack = QStackedWidget()
        self.home_view = HomeView()
        self.upload_view = UploadView()
        self.plugins_view = PluginsView()
        self.history_view = HistoryView(self.history_store)

        # Wire events
        self.upload_view.filesSelected.connect(self._on_files_selected)
        self.plugins_view.requestScan.connect(self._on_scan_usb)
        self.plugins_view.requestExecute.connect(self._on_execute_plugin)

        self.stack.addWidget(self.home_view)
        self.stack.addWidget(self.upload_view)
        self.stack.addWidget(self.plugins_view)
        self.stack.addWidget(self.history_view)

        layout.addWidget(self.sidebar)
        layout.addWidget(self.stack, 1)

        # Select first item by default
        self.sidebar.setCurrentRow(0)

    def _add_nav_item(self, text: str) -> None:
        item = QListWidgetItem(text)
        item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        self.sidebar.addItem(item)

    def _on_sidebar_changed(self) -> None:
        index = self.sidebar.currentRow()
        self.stack.setCurrentIndex(index)

    def _on_files_selected(self, files: List[Path]) -> None:
        self.selected_input_files = files
        self.inputFilesChanged.emit()
        # Update Plugins view with count
        self.plugins_view.setSelectedFilesCount(len(files))

    def _on_scan_usb(self) -> None:
        drives = find_removable_drives()
        discovered = []
        for drive in drives:
            discovered.extend(discover_plugins_on_drive(drive))
        # Also scan local 'plugins' directories: near EXE and CWD
        from pathlib import Path as _P
        import sys as _sys

        base_dir = _P(getattr(_sys, "_MEIPASS", _P(__file__).resolve().parent.parent))
        local_candidates = [
            base_dir / "plugins",
            _P.cwd() / "plugins",
        ]
        for cand in local_candidates:
            discovered.extend(discover_plugins_in_directory(cand))
        self.plugins_view.setPlugins(discovered)

    def _on_execute_plugin(self, plugin, params: Dict[str, Any]) -> None:
        if not self.selected_input_files:
            self.plugins_view.showInfo("Veuillez d'abord importer des fichiers XLS.")
            self.sidebar.setCurrentRow(1)
            return
        output_dir = Path.home() / "WinExec_Output"
        output_dir.mkdir(parents=True, exist_ok=True)
        try:
            result = execute_plugin(
                plugin.module_path,
                self.selected_input_files,
                params=params,
                output_dir=output_dir,
            )
            self.plugins_view.showInfo("Exécution terminée.")
            self.history_store.record_run(
                plugin_name=plugin.name,
                input_files=self.selected_input_files,
                output_dir=output_dir,
                result_summary=result,
            )
            self.history_view.refresh()
        except Exception as exc:  # noqa: BLE001
            self.plugins_view.showError(f"Erreur d'exécution: {exc}")


