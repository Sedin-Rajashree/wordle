import random
import sys
from pathlib import Path

from game import Game

try:
    from history import GameHistory
except ModuleNotFoundError:
    import pathlib
    import sys
    possible_path = pathlib.Path(__file__).resolve().parent.parent / "wordle"
    sys.path.append(str(possible_path))
    from history import GameHistory

WORDLIST_PATH = Path(__file__).with_name("words.txt")


def load_wordlist(path: Path) -> list[str]:
    if not path.is_file():
        raise FileNotFoundError(f"Word list not found at {path}")
    words = [line.strip().lower() for line in path.read_text(encoding="utf-8").splitlines()]
    for w in words:
        if len(w) != 5:
            raise ValueError(f"Invalid word length in word list: '{w}'")
    return words


def select_secret(words: list[str]) -> str:
    return random.choice(words)


def main() -> None:
    try:
        words = load_wordlist(WORDLIST_PATH)
    except Exception as e: 
        print(f"Error loading word list: {e}")
        sys.exit(1)

    secret = select_secret(words)
    game = Game(secret, words)
    history = GameHistory()

    print("Welcome to Wordle! Guess the 5-letter word. You have 6 attempts.")

    while not game.is_over:
        print(f"\n{game}\n")
        guess = input("Enter your guess: ").strip().lower()
        
        try:
            game.make_guess(guess)
        except ValueError as exc:
            print(f"Error: {exc}")
            continue
        except RuntimeError as exc:
            print(f"Error: {exc}")
            break

    print(f"\n{game}\n")

    if game.is_won:
        attempts = len(game.attempts)
        print(f"You got it in {attempts}/6!")
        history.record_game(won=True, attempts=attempts, word=secret)
    else:
        print(f"The word was {secret.upper()}")
        history.record_game(won=False, attempts=len(game.attempts), word=secret)

    print("\nYour stats:")
    print(history)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nGame interrupted. Goodbye!")
        sys.exit(0)
