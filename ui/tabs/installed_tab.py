from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QHBoxLayout, QLabel, QListWidget, QMessageBox, QPushButton, QSizePolicy,
    QTextEdit, QVBoxLayout, QWidget,
)

from core.pip_interface import list_installed_packages, uninstall_package
from core.pypi_api import get_package_info
from core.translator import translate
from ui.workers import TaskThread


class InstalledTab(QWidget):
    def __init__(self, lang_code):
        super().__init__()
        self.lang = lang_code
        self._threads = set()
        self.load_thread = None
        self.details_thread = None
        self.uninstall_thread = None
        self._build_ui()
        self._connect_signals()
        self._load_packages()

    def _build_ui(self):
        main_layout = QHBoxLayout(self)
        left_layout = QVBoxLayout()
        self.package_list = QListWidget()
        left_layout.addWidget(self.package_list)
        btn_layout = QHBoxLayout()
        self.refresh_btn = QPushButton(translate("Rafraîchir", self.lang))
        self.uninstall_btn = QPushButton(translate("Désinstaller", self.lang))
        btn_layout.addWidget(self.refresh_btn)
        btn_layout.addWidget(self.uninstall_btn)
        left_layout.addLayout(btn_layout)

        right_layout = QVBoxLayout()
        self.details_label = QLabel(translate("Détails du paquet sélectionné", self.lang))
        self.details_label.setAlignment(Qt.AlignLeft | Qt.AlignTop)
        self.details_text = QTextEdit()
        self.details_text.setReadOnly(True)
        self.details_text.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        right_layout.addWidget(self.details_label)
        right_layout.addWidget(self.details_text)
        main_layout.addLayout(left_layout, 1)
        main_layout.addLayout(right_layout, 1)

    def _connect_signals(self):
        self.refresh_btn.clicked.connect(self._load_packages)
        self.uninstall_btn.clicked.connect(self._uninstall_selected)
        self.package_list.currentTextChanged.connect(self._on_package_selected)

    def _start_task(self, attribute, task, args, on_result, on_error):
        thread = TaskThread(task, *args)
        setattr(self, attribute, thread)
        self._threads.add(thread)
        thread.finished.connect(lambda current=thread: self._threads.discard(current))
        thread.result_ready.connect(on_result)
        thread.error_occurred.connect(on_error)
        thread.finished.connect(thread.deleteLater)
        thread.start()

    def _load_packages(self):
        self.refresh_btn.setEnabled(False)
        self.package_list.clear()
        self.details_text.setPlainText(translate("Chargement des paquets installés...", self.lang))
        self._start_task("load_thread", list_installed_packages, (), self._on_packages_loaded, self._on_load_error)

    def _on_packages_loaded(self, packages):
        self.refresh_btn.setEnabled(True)
        self.package_list.clear()
        for package in packages:
            self.package_list.addItem(f"{package['name']} ({package['version']})")
        self.details_text.setPlainText(f"{len(packages)} {translate('paquets installés.', self.lang)}")

    def _on_load_error(self, message):
        self.refresh_btn.setEnabled(True)
        self.details_text.setPlainText(message)

    def _get_selected_name(self):
        item = self.package_list.currentItem()
        if not item:
            return None
        return item.text().rsplit(" (", 1)[0]

    def _uninstall_selected(self):
        name = self._get_selected_name()
        if not name:
            QMessageBox.warning(self, translate("Erreur", self.lang), translate("Veuillez sélectionner un paquet.", self.lang))
            return
        answer = QMessageBox.question(
            self, translate("Confirmation", self.lang),
            translate(f"Voulez-vous vraiment désinstaller {name} ?", self.lang),
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No,
        )
        if answer != QMessageBox.Yes:
            return
        self.uninstall_btn.setEnabled(False)
        self._start_task("uninstall_thread", uninstall_package, (name,), self._on_uninstalled, self._on_uninstall_error)

    def _on_uninstalled(self, _output):
        self.uninstall_btn.setEnabled(True)
        QMessageBox.information(
            self, translate("Terminé", self.lang),
            translate("Désinstallation terminée.", self.lang),
        )
        self._load_packages()

    def _on_uninstall_error(self, message):
        self.uninstall_btn.setEnabled(True)
        QMessageBox.critical(self, translate("Erreur", self.lang), message)

    def _on_package_selected(self, text):
        if not text:
            self.details_text.clear()
            return
        self.details_text.setPlainText(translate("Chargement des informations...", self.lang))
        self._start_task("details_thread", get_package_info, (self._get_selected_name(),), self._on_details_ready, self._on_details_error)

    def _on_details_error(self, message):
        self.details_text.setPlainText(message)

    def _on_details_ready(self, info):
        if not info:
            self.details_text.setPlainText(translate("Aucune information trouvée.", self.lang))
            return
        lines = [
            f"{translate('Nom', self.lang)}: {info.get('name')}",
            f"{translate('Version PyPI', self.lang)}: {info.get('version')}",
            f"{translate('Auteur', self.lang)}: {info.get('author')}",
            f"{translate('Site', self.lang)}: {info.get('home_page')}",
            f"{translate('Licence', self.lang)}: {info.get('license')}",
            "",
            translate("Résumé", self.lang) + ":",
            info.get("summary") or translate("(aucun résumé)", self.lang),
        ]
        self.details_text.setPlainText("\n".join(lines))
