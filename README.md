# 🐍 PyPack

PyPack est une application de bureau pour rechercher, installer, mettre à jour et désinstaller des paquets Python depuis une interface graphique.

## Fonctionnalités

- Recherche de projets sur PyPI et consultation de leurs métadonnées.
- Liste des paquets installés dans l'environnement Python ciblé.
- Installation et désinstallation via une invocation directe de `python -m pip` (sans shell).
- Paramètres de langue persistés dans le dossier utilisateur.
- Interface sombre et adaptative.

## Prérequis

- Python 3.10 ou supérieur
- Windows, Linux ou macOS
- Accès réseau pour la recherche PyPI et les opérations en ligne

## Installation depuis les sources

```bash
git clone https://github.com/RonGarok/PyPack.git
cd PyPack
python -m venv .venv
# Windows : .venv\Scripts\activate
# Linux/macOS : source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

## Tests

```bash
python -m unittest discover -s tests -v
```

## Notes de fiabilité

- Les commandes pip ont un délai maximal et remontent des messages d'erreur lisibles.
- Les noms de paquets sont validés avant exécution.
- Les paramètres sont enregistrés atomiquement dans le dossier de configuration utilisateur.
- La recherche ne télécharge plus l'index complet de PyPI sur le poste de l'utilisateur.

## Contributions

Les améliorations et rapports de bugs sont les bienvenus via les issues et pull requests GitHub.
