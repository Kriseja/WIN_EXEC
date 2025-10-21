from dataclasses import dataclass
from pathlib import Path
from typing import List, Dict, Any, Optional

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QPushButton,
    QListWidget,
    QListWidgetItem,
    QFormLayout,
    QLineEdit,
    QSpinBox,
    QDoubleSpinBox,
    QComboBox,
    QCheckBox,
)


@dataclass
class DiscoveredPlugin:
    name: str
    version: str
    module_path: Path
    params_schema: Optional[List[Dict[str, Any]]] = None


class PluginsView(QWidget):
    requestScan = Signal()
    requestExecute = Signal(object, dict)

    def __init__(self) -> None:
        super().__init__()
        layout = QVBoxLayout(self)

        header = QLabel("Plugins USB")
        header.setStyleSheet("font-size: 18px; font-weight: 600;")
        layout.addWidget(header)

        self.lbl_files = QLabel("Aucun fichier sélectionné.")
        layout.addWidget(self.lbl_files)

        self.btn_scan = QPushButton("Scanner les clés USB")
        self.btn_scan.clicked.connect(self.requestScan.emit)
        layout.addWidget(self.btn_scan)

        self.list_plugins = QListWidget()
        layout.addWidget(self.list_plugins, 1)

        self.btn_run = QPushButton("Exécuter le plugin sélectionné")
        self.btn_run.clicked.connect(self._on_run)
        layout.addWidget(self.btn_run)

        self.info_label = QLabel()
        layout.addWidget(self.info_label)

        self._plugins: List[DiscoveredPlugin] = []

        # Dynamic parameters form
        self.form_panel = QWidget()
        self.form_layout = QFormLayout(self.form_panel)
        layout.addWidget(self.form_panel)
        self._param_widgets: Dict[str, QWidget] = {}

        self.list_plugins.currentItemChanged.connect(self._on_selection_changed)

    def setSelectedFilesCount(self, count: int) -> None:
        if count:
            self.lbl_files.setText(f"{count} fichier(s) prêt(s) à être traités.")
        else:
            self.lbl_files.setText("Aucun fichier sélectionné.")

    def setPlugins(self, plugins: List[DiscoveredPlugin]) -> None:
        self._plugins = plugins
        self.list_plugins.clear()
        for p in plugins:
            item = QListWidgetItem(f"{p.name} v{p.version}")
            item.setData(256, p)  # Qt.UserRole
            self.list_plugins.addItem(item)
        if not plugins:
            self.showInfo("Aucun plugin trouvé sur les clés USB.")
        else:
            self.showInfo(f"{len(plugins)} plugin(s) détecté(s).")
        self._render_form(None)

    def _on_run(self) -> None:
        item = self.list_plugins.currentItem()
        if not item:
            self.showInfo("Veuillez sélectionner un plugin.")
            return
        plugin: DiscoveredPlugin = item.data(256)
        params = self._collect_params()
        self.requestExecute.emit(plugin, params)

    def showInfo(self, message: str) -> None:
        self.info_label.setStyleSheet("color: #2d7;")
        self.info_label.setText(message)

    def showError(self, message: str) -> None:
        self.info_label.setStyleSheet("color: #d33;")
        self.info_label.setText(message)

    def _on_selection_changed(self, current: QListWidgetItem, previous: QListWidgetItem) -> None:  # type: ignore[override]
        plugin: Optional[DiscoveredPlugin] = current.data(256) if current else None
        self._render_form(plugin.params_schema if plugin else None)

    def _render_form(self, schema: Optional[List[Dict[str, Any]]]) -> None:
        # Clear previous
        while self.form_layout.count():
            item = self.form_layout.takeAt(0)
            w = item.widget()
            if w is not None:
                w.deleteLater()
        self._param_widgets.clear()
        if not schema:
            return
        for field in schema:
            name = str(field.get("name"))
            label = str(field.get("label", name))
            ftype = str(field.get("type", "string"))
            default = field.get("default")
            required = bool(field.get("required", False))
            choices = field.get("choices")

            widget: QWidget
            if ftype in ("int", "integer"):
                spin = QSpinBox()
                spin.setMaximum(10**9)
                if isinstance(default, int):
                    spin.setValue(default)
                widget = spin
            elif ftype in ("float", "number"):
                dspin = QDoubleSpinBox()
                dspin.setMaximum(1e12)
                dspin.setDecimals(6)
                if isinstance(default, (int, float)):
                    dspin.setValue(float(default))
                widget = dspin
            elif ftype in ("bool", "boolean"):
                chk = QCheckBox()
                chk.setChecked(bool(default))
                widget = chk
            elif ftype in ("select", "enum") and isinstance(choices, list):
                box = QComboBox()
                for c in choices:
                    box.addItem(str(c))
                if default is not None:
                    idx = box.findText(str(default))
                    if idx >= 0:
                        box.setCurrentIndex(idx)
                widget = box
            else:
                line = QLineEdit()
                if default is not None:
                    line.setText(str(default))
                widget = line

            self._param_widgets[name] = widget
            title = label + (" *" if required else "")
            self.form_layout.addRow(title, widget)

    def _collect_params(self) -> Dict[str, Any]:
        params: Dict[str, Any] = {}
        for name, widget in self._param_widgets.items():
            if isinstance(widget, QLineEdit):
                params[name] = widget.text()
            elif isinstance(widget, QSpinBox):
                params[name] = int(widget.value())
            elif isinstance(widget, QDoubleSpinBox):
                params[name] = float(widget.value())
            elif isinstance(widget, QCheckBox):
                params[name] = bool(widget.isChecked())
            elif isinstance(widget, QComboBox):
                params[name] = widget.currentText()
        return params


