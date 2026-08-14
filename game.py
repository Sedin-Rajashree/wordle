from dataclasses import dataclass

MAX_GUESSES = 6
WORD_LENGTH = 5


@dataclass
class LetterResult:
    letter: str
    status: str  

    def __repr__(self):
        return f"{self.letter}:{self.status}"  


class GuessResult:
    """Represents the outcome of a single guess.

    The ``statuses`` list aligns with the guess characters and contains one of
    ``'correct'``, ``'present'`` or ``'absent'`` for each position.
    """

    def __init__(self, guess: str, statuses: list[str]):
        if len(guess) != len(statuses):
            raise ValueError("Guess and status length mismatch")
        self.guess = guess
        self.statuses = statuses

    def __str__(self) -> str:
        symbols = {
            "correct": "\u2713",   
            "present": "~",
            "absent": "\u2717",   
        }
        letters = "  ".join(self.guess.upper())
        status_line = "  ".join(symbols[st] for st in self.statuses)
        return f"{letters}\n{status_line}"

    def to_dict(self):
        return {"guess": self.guess, "statuses": self.statuses}


def evaluate_guess(secret: str, guess: str) -> GuessResult:
    """Evaluate a guess against the secret word.

    Handles duplicate letters correctly by first marking exact matches, then
    marking present letters only if there are remaining unmatched instances
    of that character in ``secret``.
    """
    if len(secret) != WORD_LENGTH or len(guess) != WORD_LENGTH:
        raise ValueError(f"Both secret and guess must be {WORD_LENGTH}‑letter strings")

    secret = secret.lower()
    guess = guess.lower()

    statuses = ["absent"] * WORD_LENGTH
    secret_remaining = []  
    guess_remaining_idxs = []  

    for i, (s_char, g_char) in enumerate(zip(secret, guess)):
        if g_char == s_char:
            statuses[i] = "correct"
        else:
            secret_remaining.append(s_char)
            guess_remaining_idxs.append(i)

    for i in guess_remaining_idxs:
        g_char = guess[i]
        if g_char in secret_remaining:
            statuses[i] = "present"
            secret_remaining.remove(g_char)
        else:
            statuses[i] = "absent"

    return GuessResult(guess, statuses)


class Game:
    """Manages a single Wordle game session.

    Attributes
    ----------
    secret: str
        The word the player has to guess.
    word_list: List[str]
        List of valid words.
    attempts: List[GuessResult]
        History of guesses made.
    """

    def __init__(self, secret: str, word_list: list[str]):
        if len(secret) != WORD_LENGTH:
            raise ValueError(f"Secret word must be exactly {WORD_LENGTH} letters")
        self.secret = secret.lower()
        self.word_list = [w.lower() for w in word_list]
        self.attempts: list[GuessResult] = []

    @property
    def remaining_attempts(self) -> int:
        return MAX_GUESSES - len(self.attempts)

    @property
    def is_won(self) -> bool:
        return any(r.statuses == ["correct"] * WORD_LENGTH for r in self.attempts)

    @property
    def is_over(self) -> bool:
        return len(self.attempts) >= MAX_GUESSES or self.is_won

    def make_guess(self, guess: str) -> GuessResult:
        """Process a guess and store the result.

        Raises
        ------
        ValueError
            If the guess is not a 5‑letter word, or not in the word list.
        RuntimeError
            If the game is already finished.
        """
        if self.is_over:
            raise RuntimeError("Game is already finished")
        
        guess = guess.lower()
        if len(guess) != WORD_LENGTH:
            raise ValueError(f"Guess must be exactly {WORD_LENGTH} letters")
        if guess not in self.word_list:
            raise ValueError("Guess not in word list")
            
        result = evaluate_guess(self.secret, guess)
        self.attempts.append(result)
        return result

    def __str__(self) -> str:
        lines = []
        for attempt in self.attempts:
            lines.append(str(attempt))
        for _ in range(self.remaining_attempts):
            lines.append("  ".join("_" * WORD_LENGTH))
            lines.append("  ".join(" " * WORD_LENGTH))          
        return "\n".join(lines).strip()
