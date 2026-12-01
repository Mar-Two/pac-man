"""Highscores : chargement, validation et sauvegarde du top 10."""
import json
import sys
from typing import TypeGuard


class Highscores:
    """Top 10 des scores (nom, score), chargé depuis un fichier JSON.

    Le fichier attendu a la forme
    {"highscores": [{"name": ..., "score": ...}]} (clé FILE_KEY).
    Les entrées sont gardées dans self.entries, triées du plus grand
    au plus petit score. Un même nom peut apparaître plusieurs fois.
    """

    FILE_KEY = "highscores"
    MAX_ENTRIES = 10
    NAME_MAX_LENGTH = 10
    MAX_SCORE = 99_999_999

    def __init__(self, path: str) -> None:
        """Charge les highscores dès la création de l'objet.

        Args:
            path: chemin du fichier JSON des highscores.
        """
        self.path: str = path
        self.entries: list[tuple[str, int]] = []
        self.load()

    @staticmethod
    def is_valid_name(name: object) -> TypeGuard[str]:
        """Indique si une valeur est un nom valide (lu ou tapé par le joueur).

        Valide : une chaîne de NAME_MAX_LENGTH caractères au plus, faite
        de lettres et chiffres ASCII et d'espaces, pas uniquement d'espaces.

        Args:
            name: valeur à vérifier, de n'importe quel type.

        Returns:
            True si c'est un nom valide (mypy sait alors que c'est une str).
        """
        if isinstance(name, str):
            if not name.strip():
                return False
            if not 1 <= len(name) <= Highscores.NAME_MAX_LENGTH:
                return False
            for c in name:
                if not ((c.isascii() and c.isalnum()) or c == " "):
                    return False
            return True
        return False

    @staticmethod
    def _is_valid_score(score: object) -> TypeGuard[int]:
        """Indique si une valeur est un score valide.

        Valide : un entier entre 0 et MAX_SCORE. Les booléens sont refusés
        (en Python, True et False sont aussi des int).

        Args:
            score: valeur à vérifier, de n'importe quel type.

        Returns:
            True si c'est un score valide (mypy sait alors que c'est un int).
        """
        if isinstance(score, int) and not isinstance(score, bool):
            if 0 <= score <= Highscores.MAX_SCORE:
                return True
        return False

    def _sort_and_trim(self) -> None:
        """Trie par score décroissant et garde les MAX_ENTRIES premières.

        Le tri est stable :
        à score égal, l'entrée la plus ancienne reste devant.
        """
        self.entries.sort(key=lambda entry: entry[1], reverse=True)
        self.entries = self.entries[:self.MAX_ENTRIES]

    def load(self) -> None:
        """Lit le fichier et garde les 10 meilleures entrées valides.

        Ne plante jamais : un fichier absent laisse la liste vide sans
        message ; un fichier illisible, un JSON invalide ou une mauvaise
        forme laissent la liste vide avec un warning sur stderr. Une
        entrée invalide (nom ou score) est ignorée, les autres sont gardées.
        """
        try:
            with open(self.path) as file:
                data = json.load(file)
        except FileNotFoundError:
            return
        except (OSError, ValueError) as e:
            print(f"Warning: {e}", file=sys.stderr)
            return
        if not isinstance(data, dict):
            print("Warning: invalid highscore file format, "
                  "highscores ignored", file=sys.stderr)
            return
        if not isinstance(data.get(self.FILE_KEY), list):
            print("Warning: invalid highscore file format, "
                  "highscores ignored", file=sys.stderr)
            return
        for entry in data[self.FILE_KEY]:
            if not isinstance(entry, dict):
                continue
            name = entry.get("name")
            score = entry.get("score")
            if not (self.is_valid_name(name) and self._is_valid_score(score)):
                continue
            self.entries.append((name, score))
        self._sort_and_trim()

    def add(self, name: str, score: int) -> None:
        """Ajoute un score au classement, puis le retrie et le recoupe.

        Un score au-dessus de MAX_SCORE est plafonné (compteur d'arcade).
        Une entrée invalide (nom ou score) est ignorée. Un score trop
        faible pour le top est ajouté puis aussitôt retiré par la coupe.
        Ne sauvegarde pas : appeler save() ensuite.

        Args:
            name: nom du joueur.
            score: score de la partie.
        """
        score = min(score, self.MAX_SCORE)
        if not (self.is_valid_name(name) and self._is_valid_score(score)):
            return
        self.entries.append((name, score))
        self._sort_and_trim()

    def save(self) -> None:
        """Écrit le classement dans le fichier JSON (créé s'il n'existe pas).

        Ne plante jamais : si l'écriture échoue (droits, disque plein,
        chemin invalide), un warning est affiché sur stderr.
        """
        saved_entries = [{"name": name, "score": score}
                         for name, score in self.entries]
        data = {self.FILE_KEY: saved_entries}
        try:
            with open(self.path, "w") as file:
                json.dump(data, file, indent=4)
        except OSError as e:
            print(f"Warning: {e}", file=sys.stderr)
