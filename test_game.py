
import pytest
from game import Game, evaluate_guess
from history import GameHistory


def make_game(secret: str) -> Game:
    words = ["apple", "nurse", "plead", "ghost", "crane"]
    return Game(secret, words)


def test_evaluate_all_correct():
    secret = "apple"
    guess = "apple"
    result = evaluate_guess(secret, guess)
    assert result.statuses == ["correct"] * 5
    assert str(result) == "A  P  P  L  E\n\u2713  \u2713  \u2713  \u2713  \u2713"


def test_evaluate_all_absent():
    secret = "apple"
    guess = "ghost"
    result = evaluate_guess(secret, guess)
    assert result.statuses == ["absent"] * 5


def test_evaluate_duplicate_letters():
    secret = "apple"
    guess = "plead"  
    result = evaluate_guess(secret, guess)
    assert result.statuses == ["present", "present", "present", "present", "absent"]


def test_evaluate_mix():
    secret = "crane"
    guess = "cigar"
    result = evaluate_guess(secret, guess)
    assert result.statuses == ["correct", "absent", "absent", "present", "present"]


def test_game_make_guess_not_in_list():
    game = make_game("apple")
    with pytest.raises(ValueError, match="Guess not in word list"):
        game.make_guess("abcde")


def test_game_make_guess_invalid_length():
    game = make_game("apple")
    with pytest.raises(ValueError, match="Guess must be exactly 5 letters"):
        game.make_guess("too_long")


def test_game_win_flow():
    game = make_game("apple")
    game.make_guess("nurse")
    assert not game.is_won
    assert not game.is_over
    game.make_guess("apple")
    assert game.is_won
    assert game.is_over
    assert len(game.attempts) == 2


def test_game_loss_flow():
    game = make_game("apple")
    for _ in range(6):
        game.make_guess("ghost")
    assert not game.is_won
    assert game.is_over
    assert len(game.attempts) == 6


def test_history_persistence(tmp_path):
    history_file = tmp_path / "history.json"
    history = GameHistory(str(history_file))
    assert history.total_games == 0
    history.record_game(won=True, attempts=3, word="apple")
    assert history.total_games == 1
    assert history.total_wins == 1
    assert history.current_streak == 1
    assert history.win_percentage == 100.0
    history.record_game(won=False, attempts=6, word="ghost")
    assert history.total_games == 2
    assert history.total_wins == 1
    assert history.current_streak == 0
    assert history.win_percentage == 50.0
    reloaded = GameHistory(str(history_file))
    assert reloaded.total_games == 2
    assert reloaded.total_wins == 1
    assert reloaded.current_streak == 0
    assert reloaded.best_streak == 1
