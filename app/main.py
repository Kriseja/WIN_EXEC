import sys
from pathlib import Path
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import QLocale

from app.ui.main_window import MainWindow


def main() -> None:
    app = QApplication(sys.argv)
    QLocale.setDefault(QLocale(QLocale.Language.French, QLocale.Country.France))
    app.setApplicationName("WinExec")
    # Apply theme
    # Resolve theme path for dev and PyInstaller
    base_dir = Path(getattr(sys, '_MEIPASS', Path(__file__).parent))
    qss_path = base_dir / "ui" / "theme.qss"
    if qss_path.exists():
        app.setStyleSheet(qss_path.read_text(encoding="utf-8"))
    window = MainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()


