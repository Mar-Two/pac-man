"""Constantes partagées par plusieurs modules du jeu."""
import math
import sys
from pathlib import Path


SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 768
FPS = 60

SPRITE_SIZE = 16        # taille d'origine des sprites (pixels, carrés)
SPRITE_CELL_RATIO = 0.62  # part de la case occupée par un sprite (largeur sprite / largeur case)
HUD_PANEL_WIDTH = 200   # largeur d'un panneau HUD, un à gauche et un à droite (pixels)
MAZE_MARGIN = 16        # espace entre le labyrinthe et les panneaux / bords (pixels)

# zone disponible pour dessiner le labyrinthe (pixels)
MAZE_AREA_WIDTH = SCREEN_WIDTH - 2 * HUD_PANEL_WIDTH - 2 * MAZE_MARGIN
MAZE_AREA_HEIGHT = SCREEN_HEIGHT - 2 * MAZE_MARGIN

# plus petite case autorisée : en dessous, le sprite devrait être rétréci sous SPRITE_SIZE (pixels)
MIN_CELL_SIZE = math.ceil(SPRITE_SIZE / SPRITE_CELL_RATIO)

# dossier des fichiers du jeu : le dossier temporaire de PyInstaller
# dans l'exécutable, la racine du projet sinon
BASE_DIR = Path(getattr(sys, "_MEIPASS",
                        Path(__file__).resolve().parent.parent))
ASSETS_DIR = str(BASE_DIR / "assets")
MENU_DIR = f"{ASSETS_DIR}/menu"
FONT_FILE = f"{ASSETS_DIR}/other/font.png"
FONT_WHITE_FILE = f"{ASSETS_DIR}/other/font_white.png"
FONT_YELLOW_FILE = f"{ASSETS_DIR}/other/font_yellow.png"
GHOSTS_DIR = f"{ASSETS_DIR}/ghosts"
BLUE_GHOST = f"{ASSETS_DIR}/ghosts/blue_ghost.png"
PACMAN_DIR = f"{ASSETS_DIR}/pacman"   # dossiers pacman-right, pacman-left, pacman-up, pacman-down
PACGUM_DIR = f"{ASSETS_DIR}/other/dot.png"
SPACGUM_DIR = f"{ASSETS_DIR}/other/strawberry.png"
# !!! TEMPORAIRE, DOIT ETRE PRIS DE CONFIG.JSON !!!
HIGHSCORE_FILE = str(BASE_DIR / "highscore.json")
