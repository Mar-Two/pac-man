"""État du mode triche, partagé par le menu triche, le HUD et la partie."""


class Cheats:
    """Garde l'état du mode triche, sans rien dessiner ni appliquer.

    Créé une seule fois (dans App) et partagé : le menu triche le
    modifie, le HUD et la partie (Game, Level) le lisent.

    Deux sortes de cheats :
    - les interrupteurs (invincible, freeze_ghosts, speed,
      infinite_time) restent actifs tant qu'on ne les désactive pas ;
    - les demandes (extra_lives, skip_level) sont ponctuelles : la
      partie les applique, puis les remet à zéro.
    """

    def __init__(self) -> None:
        """Démarre avec tous les cheats désactivés et aucune demande."""
        self.invincible: bool = False
        self.freeze_ghosts: bool = False
        self.speed: bool = False
        self.infinite_time: bool = False
        self.skip_level: bool = False
        self.extra_lives: int = 0

    def any_active(self) -> bool:
        """Indique si au moins un interrupteur est activé.

        Les demandes ne comptent pas : elles sont remises à zéro dès
        qu'elles sont appliquées, elles ne resteraient visibles
        qu'une image.

        Returns:
            True si au moins un interrupteur est activé, False sinon.
        """
        return any([self.invincible,
                    self.freeze_ghosts,
                    self.speed,
                    self.infinite_time])
