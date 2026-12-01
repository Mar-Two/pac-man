"""Point d'entrée du jeu : python3 pac-man.py config.json.

Vérifie qu'il y a exactement un argument (le fichier de configuration),
lit la configuration, puis lance la fenêtre du jeu.
"""
import sys

from src.app import App
from src.parsing import ConfigParser


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Config files missing.")
        sys.exit(1)
    elif len(sys.argv) > 2:
        print("One config files is allowed.")
        sys.exit(1)
    config = ConfigParser(sys.argv[1])
    window = App(config.dico_game)
    window.run()
