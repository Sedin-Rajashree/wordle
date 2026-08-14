import json
import os
from dataclasses import asdict, dataclass


@dataclass
class GameRecord:
    won: bool
    attempts: int
    word: str


class GameHistory:
    """Persist player statistics in a JSON file.

    The file is stored next to the script by default as ``history.json``.
    """

    def __init__(self, file_path: str | None = None):
        if file_path is None:
            base_dir = os.path.abspath(os.path.dirname(__file__))
            file_path = os.path.join(base_dir, "history.json")
        self.file_path = file_path
        self.records: list[GameRecord] = self._load()

    def _load(self) -> list[GameRecord]:
        if os.path.exists(self.file_path):
            try:
                with open(self.file_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if isinstance(data, list):
                    return [GameRecord(**r) for r in data]
                return []
            except Exception:  
                return []
        else:
            return []

    def _save(self):
        os.makedirs(os.path.dirname(self.file_path), exist_ok=True)
        with open(self.file_path, "w", encoding="utf-8") as f:
            json.dump([asdict(r) for r in self.records], f, indent=2)

    def record_game(self, won: bool, attempts: int, word: str):
        """Update statistics after a game finishes.

        Args:
            won: ``True`` if the player guessed the secret word, ``False`` otherwise.
            attempts: Number of guesses used.
            word: The secret word that was being guessed.
        """
        self.records.append(GameRecord(won=won, attempts=attempts, word=word))
        self._save()

    @property
    def total_games(self) -> int:
        return len(self.records)

    @property
    def total_wins(self) -> int:
        return sum(1 for r in self.records if r.won)

    @property
    def win_percentage(self) -> float:
        if self.total_games == 0:
            return 0.0
        return (self.total_wins / self.total_games) * 100.0

    @property
    def current_streak(self) -> int:
        streak = 0
        for r in reversed(self.records):
            if r.won:
                streak += 1
            else:
                break
        return streak

    @property
    def best_streak(self) -> int:
        best = 0
        current = 0
        for r in self.records:
            if r.won:
                current += 1
                best = max(best, current)
            else:
                current = 0
        return best

    def __str__(self) -> str:
        return (
            f"Games Played: {self.total_games}\n"
            f"Wins: {self.total_wins}\n"
            f"Win Percentage: {self.win_percentage:.1f}%\n"
            f"Current Streak: {self.current_streak}\n"
            f"Best Streak: {self.best_streak}"
        )
