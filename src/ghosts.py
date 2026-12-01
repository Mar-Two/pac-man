"""Les fantômes du jeu : chacun choisit sa cible à sa façon."""
from .entities import Ghost, PacMan
from .render import Image


class Chaser(Ghost):
    """Chasseur : poursuit Pac-Man directement par l'arrière."""
    def __init__(self, pos: tuple[int, int],
                 image: Image, dim_image: Image,
                 pacman: PacMan, blue_image: Image, white_image: Image):
        """Place le chasseur immobile sur une case.

        Args:
            pos: case de départ (x, y) dans la grille.
            image: sprite du fantôme, déjà agrandi à la taille du labyrinthe.
            dim_image: version sombre du sprite, affichée en alternance
                quand le fantôme attend dans son coin.
            pacman: Pac-Man, dont le fantôme lit la position.
            blue_image: sprite du fantôme quand il est mangeable.
            white_image: sprite blanc, en alternance avec le bleu quand
                le mode mangeable se termine.
        """
        super().__init__(pos, image, dim_image, pacman,
                         blue_image, white_image)
        self.timer = 200

    def choose_target(self) -> tuple[int, int]:
        """Vise la case de Pac-Man.

        Returns:
            Coordonnées (x, y) de Pac-Man.
        """
        return (self.pacman.x, self.pacman.y)


class Ambusher(Ghost):
    """Embuscade : vise devant Pac-Man pour lui couper la route."""

    AHEAD = 4   # nombre de cases visées devant Pac-Man

    def __init__(self, pos: tuple[int, int],
                 image: Image, dim_image: Image,
                 pacman: PacMan, blue_image: Image, white_image: Image):
        """Place l'embusqué immobile sur une case.

        Args:
            pos: case de départ (x, y) dans la grille.
            image: sprite du fantôme, déjà agrandi à la taille du labyrinthe.
            dim_image: version sombre du sprite, affichée en alternance
                quand le fantôme attend dans son coin.
            pacman: Pac-Man, dont le fantôme lit la position.
            blue_image: sprite du fantôme quand il est mangeable.
            white_image: sprite blanc, en alternance avec le bleu quand
                le mode mangeable se termine.
        """
        super().__init__(pos, image, dim_image, pacman,
                         blue_image, white_image)
        self.timer = 150

    def choose_target(self) -> tuple[int, int]:
        """Vise AHEAD cases devant Pac-Man, dans sa direction.

        Si Pac-Man n'a pas encore bougé, sa direction vaut (0, 0)
        et la cible est sa propre case.

        Returns:
            Coordonnées (x, y) de la case visée, peut-être hors de la
            grille : remind_target la corrige ensuite.
        """
        dx, dy = self.pacman.direction
        return (self.pacman.x + dx * self.AHEAD,
                self.pacman.y + dy * self.AHEAD)


class Pincer(Ghost):
    """Tenaille : vise le côté de Pac-Man opposé au chasseur.

    Avec le chasseur, il prend Pac-Man en étau : l'un arrive par
    derrière, l'autre par le côté opposé.
    """

    def __init__(self, pos: tuple[int, int],
                 image: Image, dim_image: Image,
                 pacman: PacMan, chaser: Chaser,
                 blue_image: Image, white_image: Image) -> None:
        """Place le fantôme immobile sur une case et retient le chasseur.

        Args:
            pos: case de départ (x, y) dans la grille.
            image: sprite du fantôme, déjà agrandi à la taille du labyrinthe.
            dim_image: version sombre du sprite, affichée en alternance
                quand le fantôme attend dans son coin.
            pacman: Pac-Man, dont le fantôme lit la position.
            chaser: le chasseur, dont la position sert à calculer la cible.
            blue_image: sprite du fantôme quand il est mangeable.
            white_image: sprite blanc, en alternance avec le bleu quand
                le mode mangeable se termine.
        """
        super().__init__(pos, image, dim_image, pacman,
                         blue_image, white_image)
        self.chaser = chaser
        self.timer = 100

    def choose_target(self) -> tuple[int, int]:
        """Vise le symétrique du chasseur par rapport à Pac-Man.

        Le déplacement qui va du chasseur à Pac-Man est appliqué une
        seconde fois à partir de Pac-Man.

        Returns:
            Coordonnées (x, y) de la case visée, peut-être hors de la
            grille : remind_target la corrige ensuite.
        """
        pos_x = (self.pacman.x - self.chaser.x) + self.pacman.x
        pos_y = (self.pacman.y - self.chaser.y) + self.pacman.y
        return (pos_x, pos_y)


class Patroller(Ghost):
    """Patrouilleur : fait le tour des coins, chasse Pac-Man s'il est proche.

    Deux seuils évitent les allers-retours : il se met en chasse sous
    CHASE_DISTANCE, et ne reprend sa ronde qu'au-delà de
    PATROL_DISTANCE. Entre les deux, il garde sa décision précédente.
    """

    CHASE_DISTANCE = 5     # plus proche que ça : poursuite de Pac-Man
    PATROL_DISTANCE = 9    # plus loin que ça : reprise de la ronde

    def __init__(self, pos: tuple[int, int],
                 image: Image, dim_image: Image,
                 pacman: PacMan, blue_image: Image, white_image: Image,
                 route: list[tuple[int, int]]) -> None:
        """Place le fantôme immobile sur une case, en mode ronde.

        Args:
            pos: case de départ (x, y) dans la grille.
            image: sprite du fantôme, déjà agrandi à la taille du labyrinthe.
            dim_image: version sombre du sprite, affichée en alternance
                quand le fantôme attend dans son coin.
            pacman: Pac-Man, dont le fantôme lit la position.
            blue_image: sprite du fantôme quand il est mangeable.
            white_image: sprite blanc, en alternance avec le bleu quand
                le mode mangeable se termine.
            route: les coins à visiter, dans l'ordre de la ronde.
        """
        super().__init__(pos, image, dim_image, pacman,
                         blue_image, white_image)
        self.route = route
        self.route_index = self.first_corner()
        self.chasing = False

    def first_corner(self) -> int:
        """Renvoie l'index du coin qui suit sa case de départ dans la ronde.

        Returns:
            L'index du premier coin à visiter (0 si la case de départ
            n'est pas un coin de la ronde).
        """
        if self.spawn_pos in self.route:
            return (self.route.index(self.spawn_pos) + 1) % len(self.route)
        return 0

    def respawn(self) -> None:
        """Replace le fantôme dans son coin, en mode ronde, au début."""
        super().respawn()
        self.route_index = self.first_corner()
        self.chasing = False

    def choose_target(self) -> tuple[int, int]:
        """Vise Pac-Man s'il est proche, sinon le prochain coin de la ronde.

        Quand le fantôme atteint le coin visé, il passe au suivant. La
        distance est celle de Manhattan, sans tenir compte des murs.

        Returns:
            Coordonnées (x, y) de Pac-Man en chasse, ou du coin visé.
        """
        distance = (abs(self.pacman.x - self.x)
                    + abs(self.pacman.y - self.y))
        if distance < self.CHASE_DISTANCE:
            self.chasing = True
        elif distance > self.PATROL_DISTANCE:
            self.chasing = False
        if self.chasing:
            return (self.pacman.x, self.pacman.y)
        if (self.x, self.y) == self.route[self.route_index]:
            self.route_index = (self.route_index + 1) % len(self.route)
            print(self.route_index)
        return self.route[self.route_index]
