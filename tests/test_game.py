"""Przebieg partii w oknie (warcaby/app.py). Bez ekranu testy są pomijane."""

from types import SimpleNamespace

import numpy as np
import pytest

pytest.importorskip("tkinter")

from test_start_screen import game  # noqa: F401  (okno gry)


@pytest.fixture
def match(game, monkeypatch):  # noqa: F811
    """Gra bez czekania na ruch komputera; ustawienie planszy podaje test."""

    def start(**pieces):
        game.board.grid = [[None] * 8 for _ in range(8)]
        for piece, row, col in pieces.values():
            game.board.grid[row][col] = piece
        return game

    game.model.model = SimpleNamespace(predict=lambda _: np.array([np.linspace(0, 1, 64)]))
    monkeypatch.setattr(game.master, "after", lambda _ms, call=None, *args: call and call(*args))
    monkeypatch.setattr(game, "animate_label", lambda: None)
    return start


def click(game, row, col):  # noqa: F811
    game.on_click(SimpleNamespace(x=col * 75 + 30, y=row * 75 + 30))


def test_player_moves_and_captures_with_a_king(match):
    game = match(k=("WK", 7, 0), b=("B", 4, 3), other=("B", 0, 1))
    click(game, 7, 0)
    click(game, 2, 5)
    assert game.board.grid[4][3] is None and game.board.grid[2][5] == "WK"
    assert game.player_turn  # komputer odpowiedział


def test_player_wins_when_the_computer_has_no_move(match):
    game = match(w=("W", 6, 5), wall=("W", 7, 6), b=("B", 6, 7))
    click(game, 6, 5)
    click(game, 5, 4)
    assert game.message == "white_wins"
    click(game, 5, 4)
    assert game.message == "white_wins" and game.selected_piece is None


def test_computer_wins_when_the_player_has_no_move(match):
    game = match(w=("W", 5, 0), a=("B", 3, 2), b=("B", 2, 1))
    game.player_turn = False
    game.model.generate_valid_move = lambda *_: "10-13"  # (2,1) -> (3,0); biały stoi pod ścianą
    game.board.grid[4][1] = "B"
    game.handle_computer_move()
    assert game.message == "black_wins"


def test_a_king_alone_keeps_the_side_in_the_game(match):
    game = match(k=("BK", 0, 1), w=("W", 5, 0), x=("W", 7, 6))
    click(game, 5, 0)
    click(game, 4, 1)
    assert game.message == "player_turn"
