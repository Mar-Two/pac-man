"""Niveau en cours : labyrinthe, Pac-Man, fantômes et contacts."""
import pygame
import sys
from mazegenerator import MazeGenerator
import random
from .colors import DARK_BLUE
from .constants import (GHOSTS_DIR, MAZE_AREA_HEIGHT, MAZE_AREA_WIDTH,
                        MIN_CELL_SIZE, PACMAN_DIR, SCREEN_HEIGHT,
                        SCREEN_WIDTH, SPRITE_CELL_RATIO,
                        PACGUM_DIR, SPACGUM_DIR, FPS, BLUE_GHOST, WHITE_GHOST)
from .entities import Ghost, PacMan
from .ghosts import Ambusher, Chaser, Pincer, Patroller
from .render import Image, Screen
from .state_machine import State, StateMachine
from .cheats import Cheats


class Level(State):
    """Un niveau : son labyrinthe, Pac-Man et les quatre fantômes.

    Recréé par la partie (Game) à chaque nouveau niveau. Il fait
    avancer les entités, gère les contacts et compte les vies
    restantes, que la partie relit à chaque image.
    """
    RELEASE_DELAYS = [60, 120, 240, 300]
    CLOSED_CELL = 15
    KEY_DIRECTIONS = {
        pygame.K_UP: (0, -1),
        pygame.K_w: (0, -1),
        pygame.K_z: (0, -1),
        pygame.K_DOWN: (0, 1),
        pygame.K_s: (0, 1),
        pygame.K_LEFT: (-1, 0),
        pygame.K_a: (-1, 0),
        pygame.K_q: (-1, 0),
        pygame.K_RIGHT: (1, 0),
        pygame.K_d: (1, 0)}
    GHOST_SPRITES = ["pinky", "inky", "blinky", "clyde"]
    PACMAN_SPRITES = {(1, 0): "right",
                      (-1, 0): "left",
                      (0, -1): "up",
                      (0, 1): "down"}
    SPEED_MULTIPLIER = 2

    def __init__(self, state_machine: StateMachine, nb_pacgum: int,
                 points_per_pacgum: int, points_per_super_pacgum: int,
                 points_per_ghost: int, level_max_time: int, lives: int,
                 score: int, cheats: Cheats, maze: MazeGenerator,
                 index: int) -> None:
        """Prépare le niveau et place les entités sur des cases libres.

        Pac-Man part près du centre, chaque fantôme près d'un coin.
        Les fantômes sont accélérés selon le niveau dès leur création.

        Args:
            state_machine: machine à états du jeu (pour la pause).
            nb_pacgum: nombre de pacgums du niveau (0 ou trop grand :
                toutes les cases libres en ont une).
            points_per_pacgum: points gagnés par pacgum.
            points_per_super_pacgum: points gagnés par super-pacgum.
            points_per_ghost: points gagnés par fantôme mangé.
            level_max_time: temps maximal du niveau, en secondes.
            lives: vies restantes de Pac-Man au début du niveau.
            score: score de la partie au début du niveau.
            cheats: état du mode triche, lu à chaque update.
            maze: labyrinthe généré pour ce niveau.
            index: index du niveau (0 pour le premier) : les fantômes
                vont un peu plus vite à chaque niveau.

        Raises:
            ValueError: si le labyrinthe est trop grand pour l'écran,
                ou si aucune case n'est libre pour placer une entité.
        """
        super().__init__(state_machine)
        self.nb_pacgum = nb_pacgum
        self.points_per_pacgum = points_per_pacgum
        self.points_per_super_pacgum = points_per_super_pacgum
        self.points_per_ghost = points_per_ghost
        self.level_max_time = level_max_time
        self.frame_left: int = 0
        self.reset_timer()
        self.maze = maze
        self.maze_grid = maze.maze
        self.maze_height = len(self.maze_grid)
        self.maze_width = len(self.maze_grid[0])
        self.lives = lives
        self.score: int = score
        self.end = False
        self.cheats = cheats
        self.index = index

        cell_size = min((MAZE_AREA_WIDTH - 1) // self.maze_width,
                        (MAZE_AREA_HEIGHT - 1) // self.maze_height)
        if cell_size < MIN_CELL_SIZE:
            raise ValueError(f"labyrinthe {self.maze_width}x"
                             f"{self.maze_height} trop grand pour l'écran")
        self.cell_size: int = cell_size

        self.sprite_size: int = int(cell_size * SPRITE_CELL_RATIO)
        self.x_offset: int = (
            SCREEN_WIDTH - self.cell_size * self.maze_width) // 2
        self.y_offset: int = (
            SCREEN_HEIGHT - self.cell_size * self.maze_height) // 2

        self.corners: list[tuple[int, int]] = [
            (0, 0),
            (0, self.maze_height - 1),
            (self.maze_width - 1, 0),
            (self.maze_width - 1, self.maze_height - 1)]

        pacman_spawn = self.find_spawn((self.maze_width // 2,
                                        self.maze_height // 2))

        ghosts_spawn = [self.find_spawn(pos) for pos in self.corners]

        sprite_size = (self.sprite_size, self.sprite_size)
        pacman_images = {
            direction: [Image(f"{PACMAN_DIR}-{name}/{frame}.png",
                              sprite_size)
                        for frame in (1, 2, 3)]
            for direction, name in self.PACMAN_SPRITES.items()}

        ghost_images = [Image(f"{GHOSTS_DIR}/{name}.png", sprite_size)
                        for name in self.GHOST_SPRITES]
        ghost_dim_images = [Image(f"{GHOSTS_DIR}/{name}_dim.png", sprite_size)
                            for name in self.GHOST_SPRITES]
        blue_ghost = Image(BLUE_GHOST, sprite_size)
        white_ghost = Image(WHITE_GHOST, sprite_size)

        self.pacman = PacMan(pacman_spawn, pacman_images)
        chaser = Chaser(ghosts_spawn[0], ghost_images[0], ghost_dim_images[0],
                        self.pacman, blue_ghost, white_ghost)
        ambusher = Ambusher(ghosts_spawn[1], ghost_images[1],
                            ghost_dim_images[1], self.pacman,
                            blue_ghost, white_ghost)
        pincer = Pincer(ghosts_spawn[2], ghost_images[2], ghost_dim_images[2],
                        self.pacman, chaser, blue_ghost, white_ghost)
        # ronde du patrouilleur : les quatre coins, dans le sens horaire
        route = [(0, 0),
                 (self.maze_width - 1, 0),
                 (self.maze_width - 1, self.maze_height - 1),
                 (0, self.maze_height - 1)]
        patroller = Patroller(ghosts_spawn[3], ghost_images[3],
                              ghost_dim_images[3], self.pacman,
                              blue_ghost, white_ghost, route)
        self.ghosts: list[Ghost] = [chaser, ambusher, pincer, patroller]
        for ghost in self.ghosts:
            ghost.increase_difficulty(self.index)
        self.release_ghosts()

        self.gum_image = Image(PACGUM_DIR)
        self.super_image = Image(SPACGUM_DIR)
        self.rand = random
        self.super_gum: set[tuple[int, int]] = set()
        self.gum: set[tuple[int, int]] = set()
        self.construct_gum()

    def on_exit(self) -> None:
        """Annule le virage en attente quand on quitte le jeu (pause, menu)."""
        self.pacman.next_direction = (0, 0)

    def handle_event(self, event: pygame.event.Event) -> None:
        """Gère la pause (Échap) et les virages de Pac-Man.

        Un virage reste en attente tant que sa touche est enfoncée.

        Args:
            event: événement reçu par la boucle principale.
        """
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.state_machine.change("pause_menu")
            elif event.key in self.KEY_DIRECTIONS:
                self.pacman.next_direction = self.KEY_DIRECTIONS[event.key]
        elif event.type == pygame.KEYUP:
            if event.key in self.KEY_DIRECTIONS:
                direction = self.KEY_DIRECTIONS[event.key]
                if direction == self.pacman.next_direction:
                    self.pacman.next_direction = (0, 0)

    def construct_supergum(self) -> None:
        """Pose une super-pacgum dans chacun des quatre coins."""
        self.super_gum = set(self.corners)

    def cell_for_gum(self) -> list[tuple[int, int]]:
        """Liste les cases où une pacgum peut être posée.

        Sont exclues : les cases fermées (le « 42 »), les coins des
        super-pacgums et la case de départ de Pac-Man.

        Returns:
            Les cases (x, y) disponibles.
        """
        pacman = (self.pacman.x, self.pacman.y)
        cells: list[tuple[int, int]] = []
        for y in range(self.maze_height):
            for x in range(self.maze_width):
                if self.maze_grid[y][x] == self.CLOSED_CELL:
                    continue
                if (x, y) in self.super_gum or (x, y) == pacman:
                    continue
                cells.append((x, y))
        return cells

    def construct_gum(self) -> None:
        """Pose les super-pacgums, puis nb_pacgum pacgums au hasard.

        Si le niveau n'a pas assez de cases libres, toutes les cases
        disponibles reçoivent une pacgum et un message le signale.
        """
        self.construct_supergum()
        cells = self.cell_for_gum()
        count = self.nb_pacgum
        if count is None:
            print(f"Warning: no pacgum count given, "
                  f"{len(cells)} pacgums placed (all free cells)",
                  file=sys.stderr)
            count = len(cells)
        elif count > len(cells):
            print(f"Warning: only {len(cells)} free cells, "
                  f"{len(cells)} pacgums placed instead of {count}",
                  file=sys.stderr)
            count = len(cells)
        self.gum = set(self.rand.sample(cells, count))

    def eat_gums(self) -> None:
        """Mange la pacgum ou la super-pacgum de la case de Pac-Man."""
        pos = (self.pacman.x, self.pacman.y)
        if pos in self.gum:
            self.score += self.points_per_pacgum
            self.gum.discard(pos)
        if pos in self.super_gum:
            self.score += self.points_per_super_pacgum
            self.super_gum.remove(pos)
            for ghost in self.ghosts:
                ghost.edible()
        if not self.gum:
            self.end = True

    def eat_ghost(self, ghost: Ghost) -> None:
        """Mange un fantôme : il retourne dans son coin.

        Ghost.respawn le replace dans son coin, où il attend RES_DELAY
        images avant de repartir.

        Args:
            ghost: le fantôme mangeable touché par Pac-Man.
        """
        self.score += self.points_per_ghost
        ghost.not_edible()
        ghost.respawn()

    def release_ghosts(self) -> None:
        """Fait partir les fantômes l'un après l'autre (RELEASE_DELAYS).

        Au début du niveau et après la perte d'une vie, le joueur a
        ainsi le temps de s'organiser avant que tous les fantômes
        soient en chasse.
        """
        for ghost, delay in zip(self.ghosts, self.RELEASE_DELAYS):
            ghost.hold(delay)

    def respawn_all_ghosts(self) -> None:
        """Replace les fantômes non mangeables, puis les relâche un à un."""
        for ghost in self.ghosts:
            if not ghost.is_edible:
                ghost.respawn()
        self.release_ghosts()

    def time_left(self) -> int:
        """Renvoie le temps restant du niveau, pour l'affichage.

        Arrondi au supérieur : le chrono affiche level_max_time au
        départ et n'affiche 0 qu'une fois le temps vraiment écoulé.

        Returns:
            Le temps restant, en secondes.
        """
        return (self.frame_left + FPS - 1) // FPS

    def reset_timer(self) -> None:
        """Remet le chrono du niveau à level_max_time secondes.

        Le chrono est compté en images : update() est appelé FPS fois
        par seconde et ne l'est plus pendant la pause, qui arrête
        donc le chrono sans rien faire de plus.
        """
        self.frame_left = self.level_max_time * FPS

    def lose_life(self) -> None:
        """Retire une vie et replace tout le monde sur sa case de départ.

        Les pacgums déjà mangées le restent. La partie (Game) relit
        les vies et gère le game over quand il n'en reste plus.
        """
        self.lives -= 1
        self.pacman.respawn()
        self.respawn_all_ghosts()

    def update(self) -> None:
        """Fait avancer le chrono, Pac-Man et les fantômes,
        puis gère les contacts.

        Temps écoulé : une vie est perdue, tout le monde est replacé et
        le chrono repart ; rien d'autre ne bouge pendant cette image.
        Une pacgum mangée rapporte ses points ; le niveau est fini
        (self.end) quand il n'en reste plus. Un contact avec un
        fantôme retire une vie et replace tout le monde, sans
        redonner de temps.

        Triche : infinite_time fige le chrono, speed fait avancer
        Pac-Man SPEED_MULTIPLIER fois par image, freeze_ghosts fige
        les fantômes, invincible ignore leurs contacts (seulement eux :
        la fin du chrono fait toujours perdre une vie).
        """

        if not self.cheats.infinite_time:
            self.frame_left -= 1
            if self.frame_left <= 0:
                self.lose_life()
                self.reset_timer()
                return

        steps = self.SPEED_MULTIPLIER if self.cheats.speed else 1
        for _ in range(steps):
            self.pacman.update(self.maze_grid)
            self.eat_gums()

        if not self.cheats.freeze_ghosts:
            for ghost in self.ghosts:
                ghost.update(self.maze_grid)

        for ghost in self.ghosts:
            if not ghost.is_active() or not self.pacman.touches(ghost):
                continue
            if ghost.is_edible:
                self.eat_ghost(ghost)
            elif not self.cheats.invincible:
                self.lose_life()
                break

    def find_spawn(self, pos: tuple[int, int]) -> tuple[int, int]:
        """Cherche la case libre la plus proche d'un point du labyrinthe.

        Les cases fermées (celles du « 42 ») sont ignorées.

        Args:
            pos: case (x, y) d'où part la recherche.

        Returns:
            Coordonnées (x, y) de la case trouvée, dans la grille.

        Raises:
            ValueError: si aucune case du labyrinthe n'est libre.
        """
        for distance in range(max(self.maze_width, self.maze_height)):
            for dy in range(-distance, distance + 1):
                for dx in range(-distance, distance + 1):
                    x = pos[0] + dx
                    y = pos[1] + dy
                    if (x < 0 or x >= self.maze_width
                            or y < 0 or y >= self.maze_height):
                        continue
                    if self.maze_grid[y][x] != self.CLOSED_CELL:
                        return (x, y)
        raise ValueError("aucune case libre pour faire spawn une entité")

    def draw_gum(self, screen: Screen, pos: tuple[int, int],
                 image: Image) -> None:
        """Dessine une pacgum, centrée dans sa case.

        Args:
            screen: écran (tableau de pixels) sur lequel dessiner.
            pos: case (x, y) de la pacgum.
            image: sprite de la pacgum ou de la super-pacgum.
        """
        x_start = pos[0] * self.cell_size + self.x_offset
        y_start = pos[1] * self.cell_size + self.y_offset
        padding_x = (self.cell_size - image.width) // 2
        padding_y = (self.cell_size - image.height) // 2
        screen.draw_image(image, x_start + padding_x, y_start + padding_y)

    def draw(self, screen: Screen) -> None:
        """Dessine les murs, centrés dans l'écran, puis les entités.

        Args:
            screen: écran (tableau de pixels) sur lequel dessiner.
        """
        cell_size = self.cell_size
        x_offset = self.x_offset
        y_offset = self.y_offset

        for y in range(self.maze_height):
            for x in range(self.maze_width):
                x_start = (x * cell_size) + x_offset
                x_end = x_start + cell_size
                y_start = (y * cell_size) + y_offset
                y_end = y_start + cell_size
                grid_value = self.maze_grid[y][x]
                if grid_value & 1:      # nord
                    screen.draw_line((x_start, y_start), (x_end, y_start),
                                     DARK_BLUE)
                if grid_value & 4:      # sud
                    screen.draw_line((x_start, y_end), (x_end, y_end),
                                     DARK_BLUE)
                if grid_value & 2:      # est
                    screen.draw_line((x_end, y_start), (x_end, y_end),
                                     DARK_BLUE)
                if grid_value & 8:      # ouest
                    screen.draw_line((x_start, y_start), (x_start, y_end),
                                     DARK_BLUE)

        for pos in self.super_gum:
            self.draw_gum(screen, pos, self.super_image)
        for pos in self.gum:
            self.draw_gum(screen, pos, self.gum_image)
        for ghost in self.ghosts:
            ghost.draw(screen, cell_size, x_offset, y_offset)
        self.pacman.draw(screen, cell_size, x_offset, y_offset)
