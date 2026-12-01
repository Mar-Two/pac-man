"""Partie en cours : enchaînement des niveaux, vies et contrôles."""
import sys
from typing import Any, TYPE_CHECKING

import pygame
from mazegenerator import MazeGenerator

from .level import Level
from .render import Screen
from .hud import Hud
from .cheats import Cheats
from .state_machine import State, StateMachine
if TYPE_CHECKING:
    from .menus import EndScreen


class Game(State):
    """Partie en cours : garde ce qui dure toute la partie.

    Les vies et l'index du niveau restent ici d'un niveau à l'autre ;
    le labyrinthe, Pac-Man et les fantômes appartiennent au niveau en
    cours (self.level), recréé à chaque nouveau niveau.
    """

    def __init__(self, state_machine: StateMachine, end_screen: "EndScreen",
                 hud: Hud, cheats: Cheats, param_game: dict[str, Any]) -> None:
        """Prépare la partie à partir de la configuration validée.

        Aucun niveau n'est encore créé : new_game() s'en charge quand le
        joueur lance une partie.

        Args:
            state_machine: machine à états qui possède cette partie.
            end_screen: écran de fin, qui reçoit le résultat de la partie.
            hud: HUD dessiné sur les côtés pendant la partie.
            cheats: état du mode triche, partagé avec le menu triche.
            param_game: configuration validée (dico_game du parsing).
        """
        super().__init__(state_machine)
        self.end_screen = end_screen
        self.hud = hud
        self.cheats = cheats
        self.param_game = param_game
        self.index = 0
        self.levels: list[tuple[int, int]] = []
        self.level: Level | None = None
        self.lives: int = self.param_game["lives"]
        self.score: int = 0
        self.create_levels()

    def create_levels(self) -> None:
        """Remplit self.levels avec la taille (largeur, hauteur) des niveaux.

        À n'appeler qu'une fois : chaque appel ajoute tous les niveaux.
        """
        for level in self.param_game['levels']:
            self.levels.append((level['width'], level['height']))

    def load_level(self) -> bool:
        """Génère le labyrinthe du niveau self.index et crée ce niveau.

        Le premier niveau utilise la seed de la config, les suivants
        un labyrinthe aléatoire (seed=0). Si la génération ou la
        création du niveau échoue, un message est affiché et le jeu
        revient au menu principal, sans traceback.

        L'appelant doit vérifier avant que self.index désigne bien un
        niveau existant (sinon, la partie est gagnée).

        Returns:
            True si le niveau est prêt, False s'il n'a pas pu être créé.
        """
        seed = self.param_game["seed"] if self.index == 0 else 0
        try:
            maze = MazeGenerator(self.levels[self.index],
                                 seed=seed, perfect=False)
            self.level = Level(self.state_machine,
                               self.param_game["pacgum"],
                               self.param_game["points_per_pacgum"],
                               self.param_game["points_per_super_pacgum"],
                               self.param_game["points_per_ghost"],
                               self.param_game["level_max_time"],
                               self.lives,
                               self.score,
                               self.cheats,
                               maze, self.index)
        except Exception as e:
            print(f"Error: level {self.index + 1} could not be generated "
                  f"({type(e).__name__}: {e}), back to main menu",
                  file=sys.stderr)
            self.state_machine.change("main_menu")
            return False
        return True

    def new_game(self) -> bool:
        """Remet la partie à zéro et charge le premier niveau.

        Les demandes de triche en attente (vies, passage de niveau)
        sont annulées ; les interrupteurs restent comme ils sont.

        Returns:
            True si le premier niveau est prêt, False sinon : la partie
            ne doit alors pas démarrer.
        """
        self.index = 0
        self.lives = self.param_game["lives"]
        self.score = 0
        self.cheats.extra_lives = 0
        self.cheats.skip_level = False
        return self.load_level()

    def on_exit(self) -> None:
        """Transmet la sortie de l'état au niveau en cours (pause, menu)."""
        assert self.level is not None
        self.level.on_exit()

    def update(self) -> None:
        """Fait avancer le niveau en cours et gère la fin de partie.

        Les vies demandées par la triche sont d'abord ajoutées au
        niveau. Le score et les vies sont recopiés depuis le niveau
        juste après son update, avant tout le reste, pour ne perdre
        aucun point. Un passage de niveau demandé par la triche
        termine le niveau. Niveau terminé : passe au suivant, ou,
        après le dernier, la partie est gagnée. Vies à 0 : la partie
        est perdue. Dans les deux cas, le résultat (avec le score) est
        donné à l'écran de fin, puis le jeu y passe. Si le niveau
        suivant ne peut pas être créé, la partie s'arrête et le jeu
        revient au menu principal.
        """
        assert self.level is not None

        if self.cheats.extra_lives > 0:
            self.level.lives += self.cheats.extra_lives
            self.cheats.extra_lives = 0

        self.level.update()

        self.score = self.level.score
        self.lives = self.level.lives

        if self.cheats.skip_level:
            self.level.end = True
            self.cheats.skip_level = False

        if self.level.end:
            self.index += 1
            if self.index >= len(self.levels):
                self.end_screen.set_result(True, self.score)
                self.state_machine.change("end_screen")
                return
            if not self.load_level():
                return

        if self.lives <= 0:
            self.end_screen.set_result(False, self.score)
            self.state_machine.change("end_screen")

    def draw(self, screen: Screen) -> None:
        """Dessine le niveau en cours, puis le HUD par-dessus.

        Args:
            screen: écran (tableau de pixels) sur lequel dessiner.
        """
        assert self.level is not None
        self.level.draw(screen)
        self.hud.draw(screen, self)

    def handle_event(self, event: pygame.event.Event) -> None:
        """Transmet un événement clavier au niveau en cours.

        Args:
            event: événement reçu par la boucle principale.
        """
        assert self.level is not None
        self.level.handle_event(event)
