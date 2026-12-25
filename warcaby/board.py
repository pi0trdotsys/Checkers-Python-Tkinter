class Board:

    def __init__(self):
        self.grid = [[None for _ in range(8)] for _ in range(8)]
        self.initialize_pieces()

    def initialize_pieces(self):
        for row in range(3):
            for col in range(8):
                if (row + col) % 2 == 1:
                    self.grid[row][col] = "B"
        for row in range(5, 8):
            for col in range(8):
                if (row + col) % 2 == 1:
                    self.grid[row][col] = "W"

    def get_possible_moves(self, row, col):
        piece = self.grid[row][col]
        if piece is None:
            return []

        directions = []
        if piece == "W":
            directions += [(-1, -1), (-1, 1)]
        elif piece == "B":
            directions += [(1, -1), (1, 1)]
        elif piece == "WK" or piece == "BK":
            directions = [(-1, -1), (-1, 1), (1, -1), (1, 1)]

        moves = []

        for dr, dc in directions:
            r, c = row + dr, col + dc
            while 0 <= r < 8 and 0 <= c < 8:
                if self.grid[r][c] is None:
                    moves.append((r, c))
                    if piece == "WK" or piece == "BK":
                        r += dr
                        c += dc
                    else:
                        break
                elif self.grid[r][c][0] != piece[0]:
                    r2, c2 = r + dr, c + dc
                    if 0 <= r2 < 8 and 0 <= c2 < 8 and self.grid[r2][c2] is None:
                        moves.append((r2, c2))
                    break
                else:
                    break
        return moves

    def move_piece(self, from_row, from_col, to_row, to_col):
        self.grid[to_row][to_col] = self.grid[from_row][from_col]
        self.grid[from_row][from_col] = None

    def remove_piece(self, row, col):
        self.grid[row][col] = None

    def position_to_coords(self, pos):
        if not (1 <= pos <= 64):
            raise ValueError(
                f"Invalid field number: {pos}. Must be in the range 1–64."
            )

        r = (pos - 1) // 4
        c = ((pos - 1) % 4) * 2 + (1 if r % 2 == 0 else 0)
        return r, c

    def get_possible_captures(self, row, col):
        """Squares to land on after a capture. A king captures from any distance."""
        piece = self.grid[row][col]
        if piece is None:
            return []

        king = piece.endswith("K")
        captures = []
        for dr, dc in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
            r, c = row + dr, col + dc
            while king and self.is_empty(r, c):
                r, c = r + dr, c + dc
            if not (0 <= r < 8 and 0 <= c < 8):
                continue
            if self.grid[r][c] is None or self.grid[r][c][0] == piece[0]:
                continue
            r, c = r + dr, c + dc
            while self.is_empty(r, c):
                captures.append((r, c))
                if not king:
                    break
                r, c = r + dr, c + dc
        return captures

    def is_empty(self, row, col):
        return 0 <= row < 8 and 0 <= col < 8 and self.grid[row][col] is None

    def captured_square(self, from_row, from_col, to_row, to_col):
        """The square of the piece jumped over on the way, or None."""
        dr = 1 if to_row > from_row else -1
        dc = 1 if to_col > from_col else -1
        for step in range(1, abs(to_row - from_row)):
            r, c = from_row + step * dr, from_col + step * dc
            if self.grid[r][c] is not None:
                return r, c
        return None

    def pieces(self, color):
        """Squares of all pieces of one color, "W" or "B", kings included."""
        return [
            (r, c)
            for r in range(8)
            for c in range(8)
            if self.grid[r][c] in (color, color + "K")
        ]

    def can_play(self, color):
        return any(
            self.get_possible_moves(r, c) or self.get_possible_captures(r, c)
            for r, c in self.pieces(color)
        )
