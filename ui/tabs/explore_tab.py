from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QHBoxLayout, QLabel, QLineEdit, QListWidget, QMessageBox, QPushButton,
    QTextEdit, QVBoxLayout, QWidget,
)

from core.pip_interface import install_package
from core.pypi_api import get_package_info, search_pypi
from core.translator import translate
from ui.workers import TaskThread


class ExploreTab(QWidget):
    def __init__(self, lang_code):
        super().__init__()
        self.lang = lang_code
        self._threads = set()
        self.search_thread = None
        self.details_thread = None
        self.install_thread = None
        self._build_ui()
        self._connect_signals()

    def _build_ui(self):
        main_layout = QHBoxLayout(self)
        left_layout = QVBoxLayout()
        search_layout = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(translate("Rechercher un paquet sur PyPI...", self.lang))
        self.search_button = QPushButton(translate("Rechercher", self.lang))
        search_layout.addWidget(self.search_input)
        search_layout.addWidget(self.search_button)
        self.results_list = QListWidget()
        self.install_button = QPushButton(translate("Installer le paquet sélectionné", self.lang))
        left_layout.addLayout(search_layout)
        left_layout.addWidget(self.results_list)
        left_layout.addWidget(self.install_button)

        right_layout = QVBoxLayout()
        self.details_label = QLabel(translate("Détails du paquet", self.lang))
        self.details_label.setAlignment(Qt.AlignLeft | Qt.AlignTop)
        self.details_text = QTextEdit()
        self.details_text.setReadOnly(True)
        right_layout.addWidget(self.details_label)
        right_layout.addWidget(self.details_text)
        main_layout.addLayout(left_layout, 1)
        main_layout.addLayout(right_layout, 1)

    def _connect_signals(self):
        self.search_button.clicked.connect(self._on_search_clicked)
        self.search_input.returnPressed.connect(self._on_search_clicked)
        self.install_button.clicked.connect(self._on_install_clicked)
        self.results_list.currentTextChanged.connect(self._on_result_selected)

    def _start_task(self, attribute, task, args, on_result, on_error):
        thread = TaskThread(task, *args)
        setattr(self, attribute, thread)
        self._threads.add(thread)
        thread.finished.connect(lambda current=thread: self._threads.discard(current))
        thread.result_ready.connect(on_result)
        thread.error_occurred.connect(on_error)
        thread.finished.connect(thread.deleteLater)
        thread.start()

    def _on_search_clicked(self):
        query = self.search_input.text().strip()
        if not query:
            QMessageBox.warning(self, translate("Erreur", self.lang), translate("Veuillez entrer un terme de recherche.", self.lang))
            return
        self.search_button.setEnabled(False)
        self.results_list.clear()
        self.details_text.setPlainText(translate("Recherche en cours...", self.lang))
        self._start_task("search_thread", search_pypi, (query,), self._on_results_ready, self._on_task_error)

    def _on_results_ready(self, results):
        self.search_button.setEnabled(True)
        self.results_list.clear()
        if not results:
            self.details_text.setPlainText(translate("Aucun paquet trouvé ou PyPI est momentanément inaccessible.", self.lang))
            return
        self.results_list.addItems(results)
        self.details_text.setPlainText(f"{len(results)} {translate('paquets trouvés.', self.lang)}")

    def _on_task_error(self, message):
        self.search_button.setEnabled(True)
        self.install_button.setEnabled(True)
        QMessageBox.critical(self, translate("Erreur", self.lang), message)

    def _get_selected_name(self):
        item = self.results_list.currentItem()
        return item.text() if item else None

    def _on_install_clicked(self):
        name = self._get_selected_name()
        if not name:
            QMessageBox.warning(self, translate("Erreur", self.lang), translate("Veuillez sélectionner un paquet.", self.lang))
            return
        self.install_button.setEnabled(False)
        self.details_text.setPlainText(translate("Installation en cours...", self.lang))
        self._start_task("install_thread", install_package, (name,), self._on_install_finished, self._on_task_error)

    def _on_install_finished(self, _output):
        self.install_button.setEnabled(True)
        QMessageBox.information(
            self, translate("Installation terminée", self.lang),
            translate("Installation terminée avec succès.", self.lang),
        )

    def _on_result_selected(self, text):
        if not text:
            self.details_text.clear()
            return
        self.details_text.setPlainText(translate("Chargement des informations...", self.lang))
        self._start_task("details_thread", get_package_info, (text,), self._on_details_ready, self._on_details_error)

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
