# TYPE_CHECKING breaks a runtime import cycle:
# board → player → ui/__init__ → renderer → board_view → board
from __future__ import annotations

from typing import TYPE_CHECKING

from pygame import Surface, draw, Color, Rect

from ..palette import Palette
from .disc_view import DiscView, DiscPlaceholderView
from ...settings import ViewSettings

if TYPE_CHECKING:
    from ...board import Board
    from ...player import Player


class BoardView:
    BORDER: int = 8
    BORDER_RADIUS: int = 16

    def __init__(self, board: Board) -> None:
        self._placeholder = DiscPlaceholderView()
        self._board = board

    def draw(self, surface: Surface) -> None:
        body: Rect = self._body_rect()
        border: int = ViewSettings.DISC_BORDER

        self._draw_border(surface, body.inflate(border * 2, border * 2))
        self._draw_body(surface, body)
        self._draw_placeholders(surface, body)
        self._draw_discs(surface, body)

    def _draw_body(self, surface: Surface, body: Rect) -> None:
        color: Color = Palette.BOARD.value

        border_radius: int = BoardView.BORDER_RADIUS - BoardView.BORDER

        draw.rect(
            surface,
            color,
            body,
            border_radius=border_radius,
        )

    def _draw_border(self, surface: Surface, body: Rect) -> None:
        color: Color = Palette.BOARD_BORDER_COLOR.value

        border_width: int = BoardView.BORDER
        border_radius: int = BoardView.BORDER_RADIUS

        draw.rect(
            surface,
            color,
            body,
            border_width,
            border_radius,
        )

    def _draw_placeholders(self, surface: Surface, body: Rect) -> None:
        board: Board = self._board

        for col in range(board.cols):
            for row in range(board.rows):
                x, y = self._cell_center(body, col, row)

                self._placeholder.draw(surface, x, y)

    def _draw_discs(self, surface: Surface, body: Rect) -> None:
        board: Board = self._board

        for col in range(board.cols):
            for row in range(board.rows):
                x, y = self._cell_center(body, col, row)
                cell: Player | None = board.cell(col, row)

                if cell is not None:
                    DiscView(cell.color.value).draw(surface, x, y)

    def _body_rect(self) -> Rect:
        """Single source of truth for the board's pixel bounds."""
        return Rect(
            ViewSettings.BOARD_WIDTH_OFFSET,
            ViewSettings.BOARD_HEIGHT_OFFSET,
            ViewSettings.BOARD_WIDTH,
            ViewSettings.BOARD_HEIGHT,
        )

    def _cell_center(self, body: Rect, col: int, row: int) -> tuple[float, float]:
        """Pixel center of a cell. Row 0 is the BOTTOM (y is flipped)."""
        board: Board = self._board

        cols, rows = board.cols, board.rows

        cell_w, cell_h = body.width / cols, body.height / rows

        return (
            body.left + (col + 0.5) * cell_w,
            body.top + (rows - row - 0.5) * cell_h,
        )

    def column_at(self, pos: tuple[int, int]) -> int | None:
        """Column under a pixel position, or None if the click is off the board."""
        body: Rect = self._body_rect()
        x, y = pos

        if not body.collidepoint(x, y):
            return None
        cell_w = body.width / self._board.cols
        # gap_x = cell_w / 2 - (ViewSettings.DISC_RADIUS + ViewSettings.DISC_BORDER)
        # return int((x - body.left - gap_x) / cell_w)
        return int((x - body.left) / cell_w)
