"""Application : fenêtre, machine à états et boucle principale.

Lancée par pac-man.py, qui lui passe la configuration validée.
"""
import pygame
from typing import Any
from .render import Screen
from .colors import BLACK
from .constants import SCREEN_WIDTH, SCREEN_HEIGHT, FPS, HIGHSCORE_FILE
from .state_machine import StateMachine
from .menus import (MainMenu, PauseMenu,
                    InstructionsScreen, HighscoresScreen,
                    EndScreen, CheatMenu)
from .game import Game
from .highscores import Highscores
from .fonts import Fonts
from .hud import Hud
from .cheats import Cheats


class App:
    """Programme principal : crée la fenêtre,
    les états et fait tourner la boucle.
    """

    def __init__(self, config_value: dict[str, Any]) -> None:
        """Prépare l'application, sans encore ouvrir la fenêtre.

        Args:
            config_value: configuration validée (dico_game du parsing),
                transmise à la partie.
        """
        self.param_game = config_value

    def run(self) -> None:
        """Ouvre la fenêtre et fait tourner
        la boucle principale à FPS images par seconde.

        Rend la main quand la machine à états s'arrête
        ou que la fenêtre est fermée.
        """
        pygame.init()
        window = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        screen = Screen(SCREEN_WIDTH, SCREEN_HEIGHT)
        pygame.display.set_caption("PacMan 42")
        clock = pygame.time.Clock()

        fonts = Fonts()
        cheats = Cheats()
        highscores = Highscores(HIGHSCORE_FILE)
        machine = StateMachine()
        end_screen = EndScreen(machine, fonts, highscores)
        hud = Hud(fonts, highscores, cheats)
        game = Game(machine, end_screen, hud, cheats, self.param_game)
        machine.add("game", game)
        machine.add("main_menu", MainMenu(machine, game))
        machine.add("pause_menu", PauseMenu(machine))
        machine.add("instructions", InstructionsScreen(machine))
        machine.add("highscores", HighscoresScreen(machine, fonts, highscores))
        machine.add("end_screen", end_screen)
        machine.add("cheat_menu", CheatMenu(machine, fonts, cheats))
        machine.change("main_menu")

        while machine.running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    machine.running = False
                else:
                    machine.handle_event(event)

            machine.update()

            screen.fill(BLACK)

            machine.draw(screen)

            screen.put_to_window(window)
            clock.tick(FPS)

        pygame.quit()
