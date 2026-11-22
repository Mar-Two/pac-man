"""Polices du jeu : créées une seule fois, puis partagées par les écrans."""
from .constants import FONT_WHITE_FILE, FONT_YELLOW_FILE
from .render import Font


class Fonts:
    """Regroupe toutes les polices du jeu, nommées selon leur rôle.

    Chaque Font charge et agrandit sa planche à la création, ce qui est
    lent : l'objet est donc créé une seule fois (dans App, après
    pygame.init()) et passé aux écrans qui écrivent du texte.

    Le blanc (ombré de bleu) sert au texte normal, le jaune (ombré
    d'orange) à ce qu'on veut mettre en valeur, comme dans les
    images des menus.
    """

    def __init__(self) -> None:
        """Charge les polices utilisées par les écrans du jeu.

        scale 2 donne des lettres de 32 pixels (écrans plein écran :
        highscores, fin de partie), scale 1 des lettres de 16 pixels
        (HUD, dont les panneaux ne font que HUD_PANEL_WIDTH de large).
        """
        self.text = Font(FONT_WHITE_FILE, 2)
        self.highlight = Font(FONT_YELLOW_FILE, 2)
        self.small_text = Font(FONT_WHITE_FILE, 1)
        self.small_highlight = Font(FONT_YELLOW_FILE, 1)
