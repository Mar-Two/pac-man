"""HUD de la partie : deux panneaux latéraux avec les infos du joueur."""
from typing import TYPE_CHECKING

from .constants import HUD_PANEL_WIDTH, MENU_DIR, PACMAN_DIR, SCREEN_WIDTH
from .fonts import Fonts
from .highscores import Highscores
from .render import Image, Screen
from .cheats import Cheats
if TYPE_CHECKING:
    from .game import Game

HUD_LEFT_FILE = f"{MENU_DIR}/hud_left.png"
HUD_RIGHT_FILE = f"{MENU_DIR}/hud_right.png"
LIFE_ICON_FILE = f"{PACMAN_DIR}-right/2.png"

# centre horizontal de chaque panneau (pixels)
LEFT_CENTER_X = HUD_PANEL_WIDTH // 2
RIGHT_CENTER_X = SCREEN_WIDTH - HUD_PANEL_WIDTH // 2

# haut de chaque valeur, 16 px sous le bas de son libellé dans l'image (pixels)
# panneau gauche
SCORE_Y = 72
HIGHSCORE_Y = 168
LIVES_Y = 264
# panneau droit
LEVEL_Y = 72
TIME_Y = 168
PACGUMS_Y = 264
SUPER_Y = 296
CHEAT_Y = 704

# icônes de vie : 4 tiennent dans les 152 px utiles du panneau
LIFE_ICON_SIZE = 24
LIFE_ICON_GAP = 8
MAX_LIFE_ICONS = 4


class Hud:
    """HUD affiché pendant la partie, dans les deux panneaux latéraux.

    Les fonds (cadre et libellés) sont des images fixes ; seules les
    valeurs sont écrites par le code, dans les zones laissées vides.
    Le HUD ne garde pas la partie : il relit ses valeurs à chaque
    draw(), elles sont donc toujours à jour.
    """

    def __init__(self, fonts: Fonts,
                 highscores: Highscores,
                 cheats: Cheats) -> None:
        """Charge une seule fois les images du HUD.

        Args:
            fonts: polices du jeu (le HUD écrit en petite police).
            highscores: meilleurs scores, pour afficher le record.
            cheats: état du mode triche, pour afficher « CHEAT ON ».
        """
        self.fonts: Fonts = fonts
        self.highscores: Highscores = highscores
        self.cheats = cheats
        self.left_panel: Image = Image(HUD_LEFT_FILE)
        self.right_panel: Image = Image(HUD_RIGHT_FILE)
        self.life_icon: Image = Image(LIFE_ICON_FILE,
                                      (LIFE_ICON_SIZE, LIFE_ICON_SIZE))

    def _draw_centered(self, screen: Screen, text: str,
                       center_x: int, y: int) -> None:
        """Écrit un texte en petite police, centré horizontalement.

        Args:
            screen: écran (tableau de pixels) sur lequel dessiner.
            text: texte à écrire.
            center_x: abscisse du centre du texte (pixels).
            y: ordonnée du haut du texte (pixels).
        """
        text_width = self.fonts.small_text.text_width(text)
        x = center_x - (text_width // 2)
        self.fonts.small_text.draw_text(screen, text, x, y)

    def _draw_lives(self, screen: Screen, lives: int) -> None:
        """Dessine une icône par vie, en rangée centrée dans le panneau gauche.

        Au plus MAX_LIFE_ICONS icônes, pour ne pas déborder du cadre.

        Args:
            screen: écran (tableau de pixels) sur lequel dessiner.
            lives: vies restantes du joueur.
        """
        if lives <= MAX_LIFE_ICONS:
            width = lives * LIFE_ICON_SIZE + (lives - 1) * LIFE_ICON_GAP
            start_x = LEFT_CENTER_X - width // 2
            for i in range(lives):
                x = start_x + i * (LIFE_ICON_SIZE + LIFE_ICON_GAP)
                screen.draw_image(self.life_icon, x, LIVES_Y)
        else:
            text = f"x{lives}"
            text_width = self.fonts.small_highlight.text_width(text)
            total_width = LIFE_ICON_SIZE + LIFE_ICON_GAP + text_width
            icon_x = LEFT_CENTER_X - total_width // 2
            text_x = icon_x + LIFE_ICON_SIZE + LIFE_ICON_GAP
            text_y = (LIVES_Y +
                      (LIFE_ICON_SIZE - self.fonts.small_highlight.cell) // 2)
            screen.draw_image(self.life_icon, icon_x, LIVES_Y)
            self.fonts.small_highlight.draw_text(screen, text, text_x, text_y)

    def _best_score(self) -> int:
        """Renvoie le meilleur score enregistré.

        Les entrées étant triées du plus grand au plus petit score, le
        record est la première.

        Returns:
            Le meilleur score, ou 0 s'il n'y a encore aucun score.
        """
        if not self.highscores.entries:
            return 0
        return self.highscores.entries[0][1]

    def draw(self, screen: Screen, game: "Game") -> None:
        """Dessine les deux panneaux, puis les valeurs de la partie.

        À gauche le score, le record et les vies ; à droite le niveau
        (« niveau actuel/nombre de niveaux »), le temps restant
        (m:ss), les pacgums restantes, et « CHEAT ON » si au moins un
        interrupteur de triche est activé. Le score affiché est plafonné
        à MAX_SCORE, comme sur l'écran de fin et dans le classement.

        Args:
            screen: écran (tableau de pixels) sur lequel dessiner.
            game: partie en cours, dont on lit les valeurs à afficher.
        """
        assert game.level is not None
        screen.draw_image(self.left_panel, 0, 0)
        screen.draw_image(self.right_panel, screen.width - HUD_PANEL_WIDTH, 0)
        best_score = str(self._best_score())
        score = min(game.score, self.highscores.MAX_SCORE)
        levels_text = f"{game.index + 1}/{len(game.levels)}"
        seconds = game.level.time_left()
        time_text = f"{seconds // 60}:{seconds % 60:02d}"
        self._draw_centered(screen, best_score, LEFT_CENTER_X, HIGHSCORE_Y)
        self._draw_lives(screen, game.lives)
        self._draw_centered(screen, levels_text, RIGHT_CENTER_X, LEVEL_Y)
        self._draw_centered(screen, str(score), LEFT_CENTER_X, SCORE_Y)
        self._draw_centered(screen, str(len(game.level.gum)),
                            RIGHT_CENTER_X, PACGUMS_Y)
        self._draw_centered(screen, time_text, RIGHT_CENTER_X, TIME_Y)
        if self.cheats.any_active():
            self._draw_centered(screen, "CHEAT ON", RIGHT_CENTER_X, CHEAT_Y)
