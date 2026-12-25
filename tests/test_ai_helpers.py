"""Testy logiki pomocniczej AI (warcaby/ai.py) bez TensorFlow i bez trenowania modelu."""

from types import SimpleNamespace

import numpy as np
import pytest

from ai import CheckersAIModel


@pytest.fixture
def ai():
    """Instancja bez konstruktora (ten ładuje albo buduje model Keras)."""
    return CheckersAIModel.__new__(CheckersAIModel)


def empty_grid():
    return [[None] * 8 for _ in range(8)]


def grid_with(**pieces):
    grid = empty_grid()
    for piece, row, col in pieces.values():
        grid[row][col] = piece
    return grid


# ── numeracja pól ───────────────────────────────────────────────────────────
def test_position_roundtrip_for_all_playable_squares(ai):
    for pos in range(1, 33):
        row, col = ai.position_to_coords(pos)
        assert ai.coords_to_position(row, col) == pos


@pytest.mark.parametrize("bad", [0, 65])
def test_position_to_coords_rejects_out_of_range(ai, bad):
    with pytest.raises(ValueError, match="Invalid position number"):
        ai.position_to_coords(bad)


@pytest.mark.parametrize("row, col", [(-1, 0), (0, 8), (0, 0), (1, 1)])
def test_coords_to_position_rejects_light_squares_and_off_board(ai, row, col):
    with pytest.raises(ValueError):
        ai.coords_to_position(row, col)


# ── reprezentacja planszy ───────────────────────────────────────────────────
def test_convert_board_to_array_encodes_pieces(ai):
    grid = grid_with(b=("B", 0, 1), w=("W", 7, 6))
    arr = ai.convert_board_to_array(grid)
    assert arr.shape == (1, 64) and arr.dtype == np.float32
    assert arr[0, 1] == 1.0 and arr[0, 7 * 8 + 6] == 2.0
    assert arr.sum() == 3.0


def test_get_black_positions_on_initial_layout(ai):
    from board import Board

    assert ai.get_black_positions(Board().grid) == list(range(1, 13))


# ── bicia ───────────────────────────────────────────────────────────────────
def test_get_valid_captures_formats_moves(ai):
    grid = grid_with(b=("B", 3, 2), w=("W", 4, 3))
    from_pos = ai.coords_to_position(3, 2)
    to_pos = ai.coords_to_position(5, 4)
    assert ai.get_valid_captures(grid, from_pos) == [f"{from_pos}x{to_pos}"]


def test_get_valid_captures_empty_when_landing_blocked(ai):
    grid = grid_with(b=("B", 3, 2), w=("W", 4, 3), x=("W", 5, 4))
    assert ai.get_valid_captures(grid, ai.coords_to_position(3, 2)) == []


# ── is_valid_move ───────────────────────────────────────────────────────────
@pytest.fixture
def board_14():
    """Czarny pionek na polu 14 (3,2); biały na (4,3)."""
    return grid_with(b=("B", 3, 2), w=("W", 4, 3))


def test_forward_step_is_valid(ai, board_14):
    assert ai.is_valid_move(board_14, "14-17", None) is True


def test_capture_jump_is_valid(ai, board_14):
    assert ai.is_valid_move(board_14, "14-23", None) is True


def test_black_cannot_move_backwards(ai, board_14):
    assert ai.is_valid_move(board_14, "14-10", None) is False


def test_target_must_be_empty(ai, board_14):
    assert ai.is_valid_move(board_14, "14-18", None) is False  # (4,3) zajęte przez białego


def test_start_must_hold_a_black_piece(ai, board_14):
    assert ai.is_valid_move(board_14, "17-21", None) is False


def test_target_off_the_board_is_invalid(ai, board_14):
    assert ai.is_valid_move(board_14, "14-64", None) is False


def test_garbage_move_string_is_invalid(ai, board_14):
    assert ai.is_valid_move(board_14, "abc", None) is False


def test_repeating_the_last_computer_move_is_rejected(ai, board_14):
    assert ai.is_valid_move(board_14, "14-17", (14, 17)) is False
    assert ai.is_valid_move(board_14, "14-17", (14, 21)) is True


# ── generate_valid_move ─────────────────────────────────────────────────────
def with_predictions(ai, probs=None):
    probs = probs if probs is not None else np.linspace(0, 1, 64)
    ai.model = SimpleNamespace(predict=lambda arr: np.array([probs]))
    return ai


def test_generate_prefers_a_capture(ai):
    with_predictions(ai)
    grid = grid_with(b=("B", 3, 2), w=("W", 4, 3), other=("B", 0, 1))
    assert ai.generate_valid_move(grid, None) == "14x23"


def test_generate_returns_a_legal_move_when_no_capture(ai):
    with_predictions(ai)
    grid = grid_with(b=("B", 0, 1))
    move = ai.generate_valid_move(grid, None)
    from_pos, to_pos = map(int, move.split("-"))
    assert from_pos == 1
    assert ai.is_valid_move(grid, move, None)


def test_generate_follows_model_preference_among_legal_moves(ai):
    probs = np.zeros(64)
    probs[5] = 1.0  # indeks 5 -> pole docelowe 6 (idx % 64 + 1)
    with_predictions(ai, probs)
    grid = grid_with(b=("B", 0, 1))  # pole 1 może iść na 5 lub 6
    assert ai.generate_valid_move(grid, None) == "1-6"


def test_generate_raises_when_black_has_no_pieces(ai):
    with_predictions(ai)
    with pytest.raises(ValueError, match="Cannot generate a valid move"):
        ai.generate_valid_move(grid_with(w=("W", 7, 0)), None)


def test_generate_moves_and_captures_with_a_king(ai):
    with_predictions(ai)
    grid = grid_with(k=("BK", 7, 0))
    assert ai.is_valid_move(grid, ai.generate_valid_move(grid, None), None)
    grid = grid_with(k=("BK", 7, 0), w=("W", 4, 3), far=("B", 0, 1))
    from_pos, to_pos = map(int, ai.generate_valid_move(grid, None).split("x"))
    assert (from_pos, to_pos) == (29, ai.coords_to_position(3, 4))


def test_generate_goes_back_when_it_is_the_only_move(ai):
    with_predictions(ai)
    grid = grid_with(k=("BK", 7, 0), a=("W", 5, 2), b=("W", 4, 3))
    assert ai.generate_valid_move(grid, (25, 29)) == "29-25"


def test_generate_goes_on_capturing_with_the_same_piece(ai):
    with_predictions(ai)
    grid = grid_with(a=("B", 0, 1), w=("W", 1, 2), b=("B", 3, 2), x=("W", 4, 3))
    assert ai.generate_valid_move(grid, None, only_from=14) == "14x23"
