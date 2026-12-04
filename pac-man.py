"""Point d'entrée du jeu : python3 pac-man.py config.json.

Vérifie qu'il y a exactement un argument (le fichier de configuration),
lit la configuration, puis lance la fenêtre du jeu.
"""
import sys

from src.app import App
from src.parsing import ConfigParser

import pygame


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 pac-man.py config.json (exactly one argument)",
              file=sys.stderr)
        sys.exit(1)
    elif len(sys.argv) > 2:
        print("Usage: python3 pac-man.py config.json (exactly one argument)",
              file=sys.stderr)
        sys.exit(1)
    config = ConfigParser(sys.argv[1])
    try:
        window = App(config.dico_game)
        window.run()
    except OSError as e:
        print(f"Error: {e}", file=sys.stderr)
        pygame.quit()
        sys.exit(1)
    except KeyboardInterrupt:
        pygame.quit()
        sys.exit(0)
