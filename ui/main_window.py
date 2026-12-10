import os
import sys

from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QMainWindow, QMessageBox, QTabWidget

from core.lang_manager import load_config
from core.translator import translate
from ui.tabs.explore_tab import ExploreTab
from ui.tabs.installed_tab import InstalledTab
from ui.tabs.settings_tab import SettingsTab


def resource_path(relative_path: str) -> str:
    """Resolve bundled resources in both source and PyInstaller builds."""
    base_path = getattr(sys, "_MEIPASS", os.path.dirname(os.path.dirname(__file__)))
    return os.path.join(base_path, relative_path)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.lang_code = load_config().get("language", "en")
        self.setWindowTitle(translate("PyPack - Gestionnaire de paquets Python", self.lang_code))
        self.setWindowIcon(QIcon(resource_path("assets/pypack.ico")))
        self.resize(1100, 720)
        self.setMinimumSize(820, 560)
        self.setStyleSheet("""
            QMainWindow, QWidget { background: #171a21; color: #e6eaf0; }
            QTabWidget::pane { border: 1px solid #303744; border-radius: 8px; }
            QTabBar::tab { background: #222833; color: #cbd3df; padding: 10px 18px; margin: 3px; border-radius: 6px; }
            QTabBar::tab:selected { background: #315b91; color: white; }
            QPushButton { background: #315b91; color: white; border: 0; border-radius: 6px; padding: 8px 13px; }
            QPushButton:hover { background: #3d70ad; }
            QPushButton:disabled { background: #414956; color: #a0a8b4; }
            QLineEdit, QTextEdit, QListWidget, QComboBox { background: #202630; color: #e6eaf0; border: 1px solid #394352; border-radius: 5px; padding: 6px; }
            QMenuBar, QMenu { background: #202630; color: #e6eaf0; }
        """)
        self._build_ui()
        self._build_menu()

    def _build_ui(self):
        tabs = QTabWidget()
        self.setCentralWidget(tabs)
        self.installed_tab = InstalledTab(self.lang_code)
        tabs.addTab(self.installed_tab, translate("Installés", self.lang_code))
        self.explore_tab = ExploreTab(self.lang_code)
        tabs.addTab(self.explore_tab, translate("Explorer PyPI", self.lang_code))
        self.settings_tab = SettingsTab(self)
        tabs.addTab(self.settings_tab, translate("Paramètres", self.lang_code))

    def _build_menu(self):
        help_menu = self.menuBar().addMenu(translate("Aide", self.lang_code))
        feedback_action = help_menu.addAction(translate("Envoyer un feedback", self.lang_code))
        feedback_action.triggered.connect(self._show_feedback_message)

    def _show_feedback_message(self):
        QMessageBox.information(
            self,
            translate("Feedback", self.lang_code),
            translate("Pour envoyer un feedback, écrivez à : Aaronsdsm@gmail.com", self.lang_code),
        )
