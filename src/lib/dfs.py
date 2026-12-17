from collections.abc import Callable
from typing import NamedTuple, TypeVar

T = TypeVar("T")

# One (dx, dy) per axis. Each is searched in BOTH directions.
# col = column index, row = row index.  row increases UPWARD (row 0 is the bottom).

# ORDER MUST MATCH AxisCounts field order.
_AXES: tuple[tuple[int, int], ...] = (
    (1, 0),  # ─  horizontal
    (0, 1),  # │  vertical
    (1, 1),  # ╱  diagonal up-right
    (1, -1),  # ╲  diagonal down-right
)


class AxisCounts(NamedTuple):
    """Run length through the origin cell, one entry per axis."""

    horizontal: int = 0
    vertical: int = 0
    diag_up: int = 0
    diag_down: int = 0

    @property
    def longest(self) -> int:
        return max(self)


def _count_direction(
    col: int,
    row: int,
    dx: int,
    dy: int,
    cols: int,
    rows: int,
    cell: Callable[[int, int], T | None],
    origin: T,
) -> int:
    """
    DFS along a single fixed direction.

    Returns the number of consecutive cells matching `origin`,
    NOT counting the starting cell. The fixed (dx, dy) guarantees
    no cell is revisited, so no visited set is needed.
    """

    next_col: int = col + dx
    next_row: int = row + dy

    if not (0 <= next_col < cols and 0 <= next_row < rows):
        return 0

    if cell(next_col, next_row) != origin:
        return 0

    return 1 + _count_direction(next_col, next_row, dx, dy, cols, rows, cell, origin)


def dfs_axis_counts(
    col: int, row: int, cols: int, rows: int, cell: Callable[[int, int], T | None]
) -> AxisCounts:
    """
    Bidirectional DFS from (col, row) along all four axes.

    col = column index, row = row index; row increases upward.
    Each axis count includes the origin cell, so an isolated
    piece yields 1 on every axis.

    Returns all zeros if the origin is out of bounds or empty.
    """

    if not (0 <= col < cols and 0 <= row < rows):
        return AxisCounts()

    origin: T | None = cell(col, row)

    if origin is None:
        return AxisCounts()

    counts: list[int] = []
    for dx, dy in _AXES:
        forward: int = _count_direction(col, row, dx, dy, cols, rows, cell, origin)
        backward: int = _count_direction(col, row, -dx, -dy, cols, rows, cell, origin)

        counts.append(forward + backward + 1)

    return AxisCounts(*counts)
