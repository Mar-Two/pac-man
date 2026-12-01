"""Menus et écrans hors partie : principal, pause, instructions,
highscores et fin de partie."""
import pygame

from .state_machine import State, StateMachine
from .render import Screen, Image, Font
from .constants import MENU_DIR, FPS
from .game import Game
from .highscores import Highscores
from .fonts import Fonts
from .cheats import Cheats

# tailles fixes en pixels (les largeurs viennent des images elles-mêmes)
HEADER_HEIGHT = 120
BUTTON_HEIGHT = 64
MARGIN_Y = 64
GAP = 48
SCORES_AREA_X = 252
SCORES_AREA_Y = 152
SCORES_AREA_WIDTH = 776
SCORES_AREA_HEIGHT = 496
END_SCORE_Y = 175
END_SCORE_HEIGHT = 66
END_NAME_X = 412
END_NAME_Y = 262
END_NAME_WIDTH = 456
END_NAME_HEIGHT = 56
END_TOP_X = 412
END_TOP_Y = 362
END_TOP_WIDTH = 456
END_TOP_HEIGHT = 296
CHEAT_MARGIN_X = 48
CHECKBOX_SIZE = 32


class Menu(State):
    """Menu générique : un en-tête et une colonne de boutons.

    Les sous-classes définissent OPTIONS, HEADER_FILE et on_select().
    Les images sont lues dans MENU_DIR : HEADER_FILE pour l'en-tête,
    <option>.png et <option>_selected.png pour chaque bouton.
    """

    OPTIONS: tuple[str, ...] = ()
    HEADER_FILE: str

    def __init__(self, state_machine: StateMachine) -> None:
        """Charge les images du menu et sélectionne le premier bouton.

        Les images sont chargées une seule fois ici,
        et non à chaque image affichée.

        Args:
            state_machine: machine à états qui possède ce menu.
        """
        super().__init__(state_machine)
        self.select: int = 0
        self.header: Image = Image(f"{MENU_DIR}/{self.HEADER_FILE}")
        self.buttons = [Image(f"{MENU_DIR}/{option}.png")
                        for option in self.OPTIONS]
        self.buttons_selected = [Image(f"{MENU_DIR}/{option}_selected.png")
                                 for option in self.OPTIONS]

    def on_enter(self) -> None:
        """Resélectionne le premier bouton à chaque ouverture du menu."""
        self.select = 0

    def on_select(self, option: str) -> None:
        """Action à faire quand un bouton est validé, à redéfinir.

        Args:
            option: nom du bouton validé, tiré de OPTIONS.
        """
        pass

    def handle_event(self, event: pygame.event.Event) -> None:
        """Navigue entre les boutons (haut/bas, W/S)
        et valide (espace, entrée).

        Args:
            event: événement reçu par la boucle principale.
        """
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_DOWN or event.key == pygame.K_s:
                self.select = (self.select + 1) % len(self.OPTIONS)
            elif (event.key == pygame.K_UP or event.key == pygame.K_w
                    or event.key == pygame.K_z):
                self.select = (self.select - 1) % len(self.OPTIONS)
            elif event.key == pygame.K_SPACE or event.key == pygame.K_RETURN:
                self.on_select(self.OPTIONS[self.select])

    def draw(self, screen: Screen) -> None:
        """Dessine le menu à tailles fixes, centré horizontalement.

        L'en-tête en haut, les boutons en colonne en dessous (le bouton
        sélectionné avec son image _selected).

        Args:
            screen: écran (tableau de pixels) sur lequel dessiner.
        """
        header_x = (screen.width - self.header.width) // 2
        header_y = MARGIN_Y
        first_button_y = header_y + HEADER_HEIGHT + GAP
        step_y = BUTTON_HEIGHT + GAP
        screen.draw_image(self.header, header_x, header_y)
        for i in range(len(self.OPTIONS)):
            button_y = first_button_y + i * step_y
            image = (self.buttons_selected[i]
                     if i == self.select else self.buttons[i])
            button_x = (screen.width - image.width) // 2
            screen.draw_image(image, button_x, button_y)


class MainMenu(Menu):
    """Menu d'accueil : jouer, voir les scores,
    lire les instructions ou quitter.
    """

    OPTIONS = ("play", "scores", "instructions", "quit")
    HEADER_FILE = "header_main.png"

    def __init__(self, state_machine: StateMachine, game: Game) -> None:
        """Prépare le menu et retient la partie à lancer.

        Args:
            state_machine: machine à états qui possède ce menu.
            game: la partie, remise à zéro par new_game() quand on joue.
        """
        super().__init__(state_machine)
        self.game = game

    def on_select(self, option: str) -> None:
        """Lance une partie, affiche les scores ou les instructions, ou quitte.

        La partie ne démarre que si son premier niveau a pu être créé.

        Args:
            option: nom du bouton validé.
        """
        if option == "play":
            if self.game.new_game():
                self.state_machine.change("game")
        elif option == "scores":
            self.state_machine.change("highscores")
        elif option == "instructions":
            self.state_machine.change("instructions")
        elif option == "quit":
            self.state_machine.running = False


class PauseMenu(Menu):
    """Menu de pause : reprendre, tricher,
    retourner au menu principal ou quitter.
    """

    OPTIONS = ("resume", "cheat", "main_menu", "quit")
    HEADER_FILE = "header_pause.png"

    def on_select(self, option: str) -> None:
        """Reprend la partie, active la triche,
        retourne au menu principal ou quitte le programme.

        Args:
            option: nom du bouton validé.
        """
        if option == "resume":
            self.state_machine.change("game")
        elif option == "cheat":
            self.state_machine.change("cheat_menu")
        elif option == "main_menu":
            self.state_machine.change("main_menu")
        elif option == "quit":
            self.state_machine.running = False

    def handle_event(self, event: pygame.event.Event) -> None:
        """Reprend la partie sur Échap, sinon laisse Menu gérer la touche.

        Échap fait comme le bouton « resume », comme Échap revient à
        l'écran précédent partout ailleurs ; les autres touches
        (flèches, Entrée) sont transmises à Menu.handle_event.

        Args:
            event: événement reçu par la boucle principale.
        """
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.state_machine.change("game")
            else:
                super().handle_event(event)


class InstructionsScreen(State):
    """Écran d'instructions : une image plein écran, Échap pour revenir."""

    def __init__(self, state_machine: StateMachine) -> None:
        """Charge l'image des instructions une seule fois.

        Args:
            state_machine: machine à états qui possède cet écran.
        """
        super().__init__(state_machine)
        self.instructions_image: Image = Image(f"{MENU_DIR}/how_to_play.png")

    def handle_event(self, event: pygame.event.Event) -> None:
        """Revient au menu principal quand on appuie sur Échap.

        Args:
            event: événement reçu par la boucle principale.
        """
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.state_machine.change("main_menu")

    def draw(self, screen: Screen) -> None:
        """Dessine l'image des instructions sur tout l'écran.

        Args:
            screen: écran (tableau de pixels) sur lequel dessiner.
        """
        screen.draw_image(self.instructions_image, 0, 0)


class _ScoresTable:
    """Classement des highscores (rang, nom, score) dessiné dans un rectangle.

    Utilisé par HighscoresScreen (grand) et EndScreen (petit) : seuls le
    rectangle et les polices changent. Interne à ce module (préfixe _).
    """

    def __init__(self, highscores: Highscores,
                 font: Font, first_font: Font,
                 x: int, y: int, width: int, height: int) -> None:
        """Retient le classement à afficher, les polices et le rectangle.

        Args:
            highscores: classement partagé (le même objet que dans App),
                donc toujours à jour.
            font: police des lignes.
            first_font: police de la 1re ligne, mise en valeur.
            x: bord gauche du rectangle, en pixels.
            y: bord haut du rectangle, en pixels.
            width: largeur du rectangle, en pixels.
            height: hauteur du rectangle, en pixels.
        """
        self.highscores = highscores
        self.font = font
        self.first_font = first_font
        self.x = x
        self.y = y
        self.width = width
        self.height = height

    def draw(self, screen: Screen) -> None:
        """Dessine une ligne par entrée, centrée dans sa bande du rectangle.

        La police est à chasse fixe : compléter chaque colonne avec des
        espaces (rang à droite, nom à gauche, score à droite) donne des
        lignes de même longueur, donc des colonnes alignées.

        Args:
            screen: écran (tableau de pixels) sur lequel dessiner.
        """
        cell = self.font.cell
        line_height = self.height // self.highscores.MAX_ENTRIES
        score_width = len(str(self.highscores.MAX_SCORE))
        name_width = self.highscores.NAME_MAX_LENGTH
        for i, entry in enumerate(self.highscores.entries):
            name = entry[0]
            score = entry[1]
            text = f"{i + 1:>2}.{name:<{name_width}}  {score:>{score_width}}"
            text_width = self.font.text_width(text)
            x = self.x + (self.width - text_width) // 2
            y = self.y + i * line_height + (line_height - cell) // 2
            if i == 0:
                self.first_font.draw_text(screen, text, x, y)
            else:
                self.font.draw_text(screen, text, x, y)


class HighscoresScreen(State):
    """Écran des highscores : le top 10 dans un cadre, Échap pour revenir."""

    def __init__(self, state_machine: StateMachine,
                 fonts: Fonts,
                 highscores: Highscores) -> None:
        """Prépare le tableau et charge l'image de fond une seule fois.

        Args:
            state_machine: machine à états qui possède cet écran.
            fonts: polices du jeu, créées dans App.
            highscores: classement partagé, créé dans App.
        """
        super().__init__(state_machine)
        self.fonts: Fonts = fonts
        self.highscores: Highscores = highscores
        self.scores_table = _ScoresTable(highscores,
                                         fonts.text, fonts.highlight,
                                         SCORES_AREA_X, SCORES_AREA_Y,
                                         SCORES_AREA_WIDTH, SCORES_AREA_HEIGHT)
        self.background: Image = Image(f"{MENU_DIR}/highscores_background.png")

    def handle_event(self, event: pygame.event.Event) -> None:
        """Revient au menu principal quand on appuie sur Échap.

        Args:
            event: événement reçu par la boucle principale.
        """
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.state_machine.change("main_menu")

    def draw(self, screen: Screen) -> None:
        """Dessine le fond, puis le classement (ou « No scores yet »).

        Args:
            screen: écran (tableau de pixels) sur lequel dessiner.
        """
        screen.draw_image(self.background, 0, 0)
        cell = self.fonts.text.cell
        if not self.highscores.entries:
            no_scores = "No scores yet"
            text_width = self.fonts.highlight.text_width(no_scores)
            x = SCORES_AREA_X + (SCORES_AREA_WIDTH - text_width) // 2
            y = SCORES_AREA_Y + (SCORES_AREA_HEIGHT - cell) // 2
            self.fonts.highlight.draw_text(screen, no_scores, x, y)
        self.scores_table.draw(screen)


class EndScreen(State):
    """Écran de fin de partie : résultat, score final et saisie du nom.

    Le fond change selon la victoire ou la défaite. Le joueur tape son
    nom (lettres, chiffres, espaces), Entrée l'enregistre dans le top 10,
    Échap revient au menu sans enregistrer. Le top 10 est affiché en petit.
    """

    CURSOR_BLINK = FPS // 2   # images entre deux changements du curseur

    def __init__(self, state_machine: StateMachine,
                 fonts: Fonts,
                 highscores: Highscores) -> None:
        """Prépare l'écran et charge les deux fonds une seule fois.

        Args:
            state_machine: machine à états qui possède cet écran.
            fonts: polices du jeu, créées dans App.
            highscores: classement partagé, créé dans App.
        """
        super().__init__(state_machine)
        self.fonts: Fonts = fonts
        self.highscores: Highscores = highscores
        self.scores_table = _ScoresTable(highscores,
                                         fonts.small_text,
                                         fonts.small_highlight,
                                         END_TOP_X, END_TOP_Y,
                                         END_TOP_WIDTH, END_TOP_HEIGHT)
        self.win_background: Image = Image(f"{MENU_DIR}/game_won.png")
        self.lose_background: Image = Image(f"{MENU_DIR}/game_over.png")
        self.won: bool = False
        self.score: int = 0
        self.name: str = ""
        self.frame = 0

    def on_enter(self) -> None:
        """Vide le nom et fait repartir le curseur visible."""
        self.name = ""
        self.frame = 0

    def set_result(self, won: bool, score: int) -> None:
        """Retient le résultat de la partie à afficher.

        À appeler AVANT state_machine.change("end_screen"), sinon l'écran
        affiche le résultat de la partie précédente. Le score est plafonné
        à MAX_SCORE, comme il le sera dans le classement.

        Args:
            won: True si la partie est gagnée, False si elle est perdue.
            score: score final de la partie.
        """
        self.won = won
        self.score = min(score, self.highscores.MAX_SCORE)

    def handle_event(self, event: pygame.event.Event) -> None:
        """Gère la saisie du nom au clavier.

        Une lettre, un chiffre ou un espace est ajouté (majuscule avec
        Shift) tant que le nom fait moins de NAME_MAX_LENGTH caractères :
        pour ces touches, le code de la touche est le code ASCII du
        caractère. Retour arrière efface, Entrée enregistre si le nom est
        valide, Échap revient au menu sans enregistrer.

        Args:
            event: événement reçu par la boucle principale.
        """
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.state_machine.change("main_menu")
            elif event.key == pygame.K_RETURN:
                if self.highscores.is_valid_name(self.name):
                    self.highscores.add(self.name, self.score)
                    self.highscores.save()
                    self.state_machine.change("main_menu")
            elif event.key == pygame.K_BACKSPACE:
                self.name = self.name[:-1]
            elif (pygame.K_a <= event.key <= pygame.K_z
                    or pygame.K_0 <= event.key <= pygame.K_9
                    or event.key == pygame.K_SPACE):
                if len(self.name) < self.highscores.NAME_MAX_LENGTH:
                    if event.mod & pygame.KMOD_SHIFT:
                        self.name += chr(event.key).upper()
                    else:
                        self.name += chr(event.key)

    def update(self) -> None:
        """Compte les images, pour faire clignoter le curseur."""
        self.frame += 1

    def draw(self, screen: Screen) -> None:
        """Dessine le fond, le score, le nom avec son curseur et le top 10.

        Le nom est centré comme s'il avait toujours son curseur, pour ne
        pas bouger quand le curseur clignote.

        Args:
            screen: écran (tableau de pixels) sur lequel dessiner.
        """
        cursor_visible = (self.frame // self.CURSOR_BLINK) % 2 == 0
        if not self.won:
            screen.draw_image(self.lose_background, 0, 0)
        else:
            screen.draw_image(self.win_background, 0, 0)
        cell = self.fonts.text.cell
        score_text = f"SCORE:{self.score}"
        score_width = self.fonts.highlight.text_width(score_text)
        name_width = self.fonts.text.text_width(self.name + "_")
        score_x = (screen.width - score_width) // 2
        score_y = END_SCORE_Y + (END_SCORE_HEIGHT - cell) // 2
        name_x = END_NAME_X + (END_NAME_WIDTH - name_width) // 2
        name_y = END_NAME_Y + (END_NAME_HEIGHT - cell) // 2
        self.fonts.highlight.draw_text(screen, score_text, score_x, score_y)
        self.fonts.text.draw_text(screen, self.name, name_x, name_y)
        if cursor_visible:
            cursor_x = name_x + self.fonts.text.text_width(self.name)
            self.fonts.text.draw_text(screen, "_", cursor_x, name_y)
        self.scores_table.draw(screen)


class CheatMenu(State):
    """Menu triche, ouvert depuis la pause : une ligne par cheat.

    Les interrupteurs (et SKIP LEVEL, annulable) ont une case à
    cocher ; +1 LIFE affiche le nombre de vies demandées. La ligne
    sélectionnée est écrite en jaune, indépendamment de l'état du
    cheat. Le menu ne fait que modifier Cheats : la partie applique
    les effets quand elle reprend.
    """

    OPTIONS = ("INVINCIBLE",
               "FREEZE GHOSTS",
               "SPEED",
               "INFINITE TIME",
               "+1 LIFE",
               "SKIP LEVEL")

    def __init__(self, state_machine: StateMachine,
                 fonts: Fonts,
                 cheats: Cheats) -> None:
        """Charge une seule fois le fond et les deux images de case.

        Args:
            state_machine: machine à états qui possède ce menu.
            fonts: polices du jeu, créées dans App.
            cheats: état du mode triche, partagé avec le HUD et la partie.
        """
        super().__init__(state_machine)
        self.fonts: Fonts = fonts
        self.cheats: Cheats = cheats
        self.background: Image = Image(f"{MENU_DIR}/cheats_background.png")
        self.checkbox_on: Image = Image(f"{MENU_DIR}/checkbox_on.png")
        self.checkbox_off: Image = Image(f"{MENU_DIR}/checkbox_off.png")
        self.select: int = 0

    def _is_active(self, option: str) -> bool | None:
        """Renvoie l'état de la case d'une option.

        Args:
            option: nom de l'option, tiré de OPTIONS.

        Returns:
            True ou False pour une option avec case (cochée ou non),
            None pour une option sans case (+1 LIFE).
        """
        if option == "INVINCIBLE":
            return self.cheats.invincible
        elif option == "FREEZE GHOSTS":
            return self.cheats.freeze_ghosts
        elif option == "SPEED":
            return self.cheats.speed
        elif option == "INFINITE TIME":
            return self.cheats.infinite_time
        elif option == "SKIP LEVEL":
            return self.cheats.skip_level
        return None

    def _activate(self, option: str) -> None:
        """Applique l'appui sur Entrée à une option.

        Inverse un interrupteur ou SKIP LEVEL (un second appui annule
        la demande) ; +1 LIFE ajoute une vie de plus à la demande.

        Args:
            option: nom de l'option validée, tiré de OPTIONS.
        """
        if option == "INVINCIBLE":
            self.cheats.invincible = not self.cheats.invincible
        elif option == "FREEZE GHOSTS":
            self.cheats.freeze_ghosts = not self.cheats.freeze_ghosts
        elif option == "SPEED":
            self.cheats.speed = not self.cheats.speed
        elif option == "INFINITE TIME":
            self.cheats.infinite_time = not self.cheats.infinite_time
        elif option == "+1 LIFE":
            self.cheats.extra_lives += 1
        elif option == "SKIP LEVEL":
            self.cheats.skip_level = not self.cheats.skip_level

    def on_enter(self) -> None:
        """Remet le curseur sur la première ligne à chaque ouverture."""
        self.select = 0

    def handle_event(self, event: pygame.event.Event) -> None:
        """Déplace la sélection, active l'option ou revient à la pause.

        Haut/bas (ou W/S) bouclent d'une extrémité à l'autre, Entrée
        ou Espace activent la ligne sélectionnée, Échap revient au
        menu pause.

        Args:
            event: événement reçu par la boucle principale.
        """
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_DOWN or event.key == pygame.K_s:
                self.select = (self.select + 1) % len(self.OPTIONS)
            elif (event.key == pygame.K_UP or event.key == pygame.K_w
                    or event.key == pygame.K_z):
                self.select = (self.select - 1) % len(self.OPTIONS)
            elif event.key == pygame.K_SPACE or event.key == pygame.K_RETURN:
                self._activate(self.OPTIONS[self.select])
            elif event.key == pygame.K_ESCAPE:
                self.state_machine.change("pause_menu")

    def draw(self, screen: Screen) -> None:
        """Dessine le fond, puis une ligne par option dans le cadre.

        Les lignes se partagent la hauteur du cadre ; le nom est à
        gauche, la case (ou le nombre de vies demandées) à droite,
        alignés sur le même y.

        Args:
            screen: écran (tableau de pixels) sur lequel dessiner.
        """
        screen.draw_image(self.background, 0, 0)
        row_height = SCORES_AREA_HEIGHT // len(self.OPTIONS)
        for i, option in enumerate(self.OPTIONS):
            y = (SCORES_AREA_Y + i * row_height +
                 (row_height - CHECKBOX_SIZE) // 2)
            font = (self.fonts.highlight
                    if i == self.select else self.fonts.text)
            font.draw_text(screen, option, SCORES_AREA_X + CHEAT_MARGIN_X, y)
            active = self._is_active(option)
            right_x = (SCORES_AREA_X + SCORES_AREA_WIDTH -
                       CHEAT_MARGIN_X - CHECKBOX_SIZE)
            if active is not None:
                if active:
                    screen.draw_image(self.checkbox_on, right_x, y)
                else:
                    screen.draw_image(self.checkbox_off, right_x, y)
            else:
                pending = ""
                if option == "+1 LIFE" and self.cheats.extra_lives > 0:
                    pending = f"+{self.cheats.extra_lives}"
                if pending:
                    width = self.fonts.highlight.text_width(pending)
                    x = (SCORES_AREA_X + SCORES_AREA_WIDTH -
                         CHEAT_MARGIN_X - width)
                    self.fonts.highlight.draw_text(screen, pending, x, y)
