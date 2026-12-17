from .player import Player
from .lib.dfs import dfs_axis_counts
from .settings import GameRules


class _BoardColumn:
    """A single column of cells. Index 0 is the BOTTOM cell."""

    def __init__(self, height: int) -> None:
        self._height: int = height
        self._cells: list[Player | None] = [None] * height
        self._next_free: int = 0

    def drop_piece(self, player: Player) -> int | None:
        """Place a piece; return the row it landed on, or None if full."""
        if self.is_full:
            return None
        row = self._next_free
        self._cells[row] = player
        self._next_free += 1
        return row

    @property
    def is_full(self) -> bool:
        return self._next_free >= self._height

    def clear(self) -> None:
        self._cells = [None] * self._height
        self._next_free = 0

    def __getitem__(self, row: int) -> Player | None:
        return self._cells[row]

    def __len__(self) -> int:
        return self._height


class Board:
    def __init__(
        self,
    ) -> None:
        self._cols: int = GameRules.COLS
        self._rows: int = GameRules.ROWS
        self._win_streak: int = GameRules.WIN_STREAK
        self._last_move: tuple[int, int] | None = None
        self._columns: list[_BoardColumn] = [
            _BoardColumn(self._rows) for _ in range(self._cols)
        ]

    def drop_piece(self, player: Player, col_idx: int) -> bool:
        if not 0 <= col_idx < self._cols:
            return False

        row_idx = self._columns[col_idx].drop_piece(player)
        if row_idx is None:
            return False

        self._last_move = (col_idx, row_idx)
        return True

    @property
    def is_full(self) -> bool:
        return all(col.is_full for col in self._columns)

    @property
    def cols(self) -> int:
        return self._cols

    @property
    def rows(self) -> int:
        return self._rows

    def cell(self, col: int, row: int) -> Player | None:
        """Row 0 is the bottom row."""
        return self._columns[col][row]

    def clear(self) -> None:
        for col in self._columns:
            col.clear()

        self._last_move = None

    def check_winner(self) -> Player | None:
        """
        Return the player who completed a streak on the most recent move.

        Only the last move can create a win, so only lines through that
        cell are searched. Returns None if no move has been made, the
        cell is empty, or no streak reached WIN_STREAK.
        """
        if self._last_move is None:
            return None

        col, row = self._last_move
        player: Player | None = self.cell(col, row)

        if player is None:
            return None

        longest = dfs_axis_counts(col, row, self._cols, self._rows, self.cell).longest

        if longest >= self._win_streak:
            return player

        return None
