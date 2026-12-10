from PySide6.QtWidgets import QComboBox, QLabel, QMessageBox, QVBoxLayout, QWidget

from core.lang_manager import load_config, save_config

LANGUAGES = {
    "Français": "fr",
    "English": "en",
    "Deutsch": "de",
    "Español": "es",
    "Italiano": "it",
    "Português": "pt",
    "Nederlands": "nl",
    "Polski": "pl",
    "Svenska": "sv",
}


class SettingsTab(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        layout = QVBoxLayout(self)
        self.label = QLabel("Langue :")
        self.combo = QComboBox()
        self.combo.addItems(LANGUAGES.keys())
        current_lang = load_config().get("language", "en")
        for name, code in LANGUAGES.items():
            if code == current_lang:
                self.combo.setCurrentText(name)
                break
        layout.addWidget(self.label)
        layout.addWidget(self.combo)
        self.combo.currentTextChanged.connect(self.change_language)

    def change_language(self, lang_name):
        lang_code = LANGUAGES.get(lang_name)
        if not lang_code:
            return
        config = load_config()
        config["language"] = lang_code
        try:
            save_config(config)
        except OSError as exc:
            QMessageBox.critical(self, "Erreur", f"Impossible d'enregistrer les paramètres : {exc}")
            return
        QMessageBox.information(
            self,
            "Langue changée",
            "La langue a été enregistrée. Redémarrez PyPack pour appliquer les changements.",
        )
