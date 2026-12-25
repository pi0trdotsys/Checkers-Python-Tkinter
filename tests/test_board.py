"""Testy planszy warcabów (warcaby/board.py)."""

import pytest

from board import Board


def empty_board():
    board = Board()
    board.grid = [[None] * 8 for _ in range(8)]
    return board


def place(board, **pieces):
    """place(board, a=("B", 3, 2)) – ustawia pionki na planszy."""
    for piece, row, col in pieces.values():
        board.grid[row][col] = piece
    return board


# ── ustawienie początkowe ───────────────────────────────────────────────────
def test_initial_position_has_twelve_pieces_per_side_on_dark_squares():
    board = Board()
    black = [(r, c) for r in range(8) for c in range(8) if board.grid[r][c] == "B"]
    white = [(r, c) for r in range(8) for c in range(8) if board.grid[r][c] == "W"]
    assert len(black) == len(white) == 12
    assert all(r < 3 and (r + c) % 2 == 1 for r, c in black)
    assert all(r > 4 and (r + c) % 2 == 1 for r, c in white)


def test_middle_rows_start_empty():
    board = Board()
    assert all(board.grid[r][c] is None for r in (3, 4) for c in range(8))


# ── numeracja pól ───────────────────────────────────────────────────────────
def test_position_to_coords_known_values():
    board = Board()
    assert board.position_to_coords(1) == (0, 1)
    assert board.position_to_coords(4) == (0, 7)
    assert board.position_to_coords(5) == (1, 0)
    assert board.position_to_coords(32) == (7, 6)


def test_playable_squares_map_to_unique_dark_squares():
    board = Board()
    coords = [board.position_to_coords(p) for p in range(1, 33)]
    assert len(set(coords)) == 32
    assert all(0 <= r < 8 and 0 <= c < 8 and (r + c) % 2 == 1 for r, c in coords)


@pytest.mark.parametrize("bad", [0, -1, 65])
def test_position_to_coords_rejects_numbers_outside_range(bad):
    with pytest.raises(ValueError, match="Invalid field number"):
        Board().position_to_coords(bad)


# ── ruchy ───────────────────────────────────────────────────────────────────
def test_empty_square_has_no_moves():
    assert empty_board().get_possible_moves(3, 3) == []


def test_white_man_moves_up_and_black_man_moves_down():
    board = place(empty_board(), w=("W", 5, 2), b=("B", 2, 1))
    assert sorted(board.get_possible_moves(5, 2)) == [(4, 1), (4, 3)]
    assert sorted(board.get_possible_moves(2, 1)) == [(3, 0), (3, 2)]


def test_man_at_the_edge_has_one_move():
    board = place(empty_board(), w=("W", 5, 0))
    assert board.get_possible_moves(5, 0) == [(4, 1)]


def test_own_piece_blocks_a_move():
    board = place(empty_board(), a=("W", 5, 2), b=("W", 4, 1))
    assert board.get_possible_moves(5, 2) == [(4, 3)]


def test_man_can_jump_over_an_enemy_into_an_empty_square():
    board = place(empty_board(), b=("B", 3, 2), w=("W", 4, 3))
    assert (5, 4) in board.get_possible_moves(3, 2)


def test_jump_is_blocked_when_landing_square_is_occupied():
    board = place(empty_board(), b=("B", 3, 2), w=("W", 4, 3), x=("W", 5, 4))
    assert (5, 4) not in board.get_possible_moves(3, 2)


def test_king_slides_along_all_diagonals():
    board = place(empty_board(), k=("WK", 4, 3))
    moves = board.get_possible_moves(4, 3)
    assert len(moves) == 13
    assert {(0, 7), (7, 0), (1, 0), (7, 6)} <= set(moves)


def test_king_stops_at_own_piece():
    board = place(empty_board(), k=("WK", 4, 3), own=("WK", 2, 1))
    moves = board.get_possible_moves(4, 3)
    assert (3, 2) in moves and (2, 1) not in moves and (1, 0) not in moves


# ── zbijanie ────────────────────────────────────────────────────────────────
def test_empty_square_has_no_captures():
    assert empty_board().get_possible_captures(0, 0) == []


def test_man_capture_forward_and_backward():
    board = place(empty_board(), b=("B", 3, 2), fwd=("W", 4, 3), back=("W", 2, 1))
    assert sorted(board.get_possible_captures(3, 2)) == [(1, 0), (5, 4)]


def test_capture_requires_empty_landing_square():
    board = place(empty_board(), b=("B", 3, 2), w=("W", 4, 3), x=("W", 5, 4))
    assert board.get_possible_captures(3, 2) == []


def test_no_capture_over_own_piece():
    board = place(empty_board(), b=("B", 3, 2), own=("B", 4, 3))
    assert board.get_possible_captures(3, 2) == []


def test_capture_near_the_edge_does_not_leave_the_board():
    board = place(empty_board(), b=("B", 6, 1), w=("W", 7, 0))
    assert board.get_possible_captures(6, 1) == []


# ── przesuwanie i usuwanie ──────────────────────────────────────────────────
def test_move_and_remove_piece():
    board = place(empty_board(), w=("W", 5, 2))
    board.move_piece(5, 2, 4, 3)
    assert board.grid[5][2] is None and board.grid[4][3] == "W"
    board.remove_piece(4, 3)
    assert board.grid[4][3] is None


# ── damki ───────────────────────────────────────────────────────────────────
def test_king_captures_from_a_distance_and_lands_anywhere_behind():
    board = place(empty_board(), k=("WK", 7, 0), b=("B", 4, 3))
    assert sorted(board.get_possible_captures(7, 0)) == [(0, 7), (1, 6), (2, 5), (3, 4)]
    assert board.captured_square(7, 0, 1, 6) == (4, 3)


def test_king_does_not_capture_its_own_man_or_two_pieces_in_a_row():
    board = place(empty_board(), k=("WK", 7, 0), own=("W", 4, 3))
    assert board.get_possible_captures(7, 0) == []
    assert (4, 3) not in board.get_possible_moves(7, 0)
    board = place(empty_board(), k=("BK", 7, 0), a=("W", 5, 2), b=("WK", 4, 3))
    assert board.get_possible_captures(7, 0) == []


def test_man_captures_a_king():
    board = place(empty_board(), w=("W", 5, 2), k=("BK", 4, 3))
    assert board.get_possible_captures(5, 2) == [(3, 4)]


def test_side_with_only_a_king_can_still_play():
    board = place(empty_board(), k=("BK", 4, 3))
    assert board.can_play("B") and not board.can_play("W")


def test_blocked_side_cannot_play():
    board = place(empty_board(), b=("B", 6, 7), w=("W", 7, 6))
    assert not board.can_play("B")
