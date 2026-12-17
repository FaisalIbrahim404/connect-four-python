from collections.abc import Mapping

from pygame import Color, Rect, Surface, draw
from pygame.font import Font

from ..palette import Palette
from .disc_view import DiscView
from ...player import Player, PlayerSlot


class ScoreboardView:
    NAME_SIZE: int = 28
    COUNT_SIZE: int = 56
    TURN_SIZE: int = 56

    DISC_RADIUS: float = 10.0
    COUNT_BOX_HEIGHT: int = 84
    HEADER_GAP: int = 12
    BLOCK_GAP: int = 30
    TURN_GAP: int = 30
    CORNER_RADIUS: int = 12
    BOX_BORDER: int = 2
    TEXT_COLOR: Color = Color(255, 255, 255)

    def __init__(self, x: float, y: float, width: float) -> None:
        self._x: float = x
        self._y: float = y
        self._bottom: float = y
        self._width: float = width

        self._name_font: Font = Font(None, self.NAME_SIZE)
        self._count_font: Font = Font(None, self.COUNT_SIZE)
        self._turn_font: Font = Font(None, self.TURN_SIZE)

    @property
    def bottom(self) -> float:
        return self._bottom

    def draw(
        self,
        surface: Surface,
        players: tuple[Player, Player],
        win_counts: Mapping[PlayerSlot, int],
        current_player: Player | None,
    ) -> None:
        y: float = self._y

        for player in players:
            y = self._draw_player_block(surface, player, win_counts[player.slot], y)
            y += self.BLOCK_GAP

        if current_player is not None:
            y += self._draw_turn(surface, current_player, y + self.TURN_GAP)

        self._bottom = y + self.COUNT_BOX_HEIGHT

    def _draw_player_block(
        self,
        surface: Surface,
        player: Player,
        win_counts: int,
        y: float,
    ) -> float:
        name_surf: Surface = self._name_font.render(
            player.name.upper(), True, self.TEXT_COLOR
        )
        self._draw_disc_and_text(
            surface, player, name_surf, y, self.DISC_RADIUS, self.HEADER_GAP
        )
        header_h: float = max(self.DISC_RADIUS * 2, name_surf.get_height())
        y += header_h + self.HEADER_GAP

        box = Rect(self._x, y, self._width, self.COUNT_BOX_HEIGHT)
        draw.rect(surface, Palette.BOARD.value, box, border_radius=self.CORNER_RADIUS)
        draw.rect(
            surface,
            Palette.BOARD_BORDER_COLOR.value,
            box,
            self.BOX_BORDER,
            border_radius=self.CORNER_RADIUS,
        )

        count_surf: Surface = self._count_font.render(
            str(win_counts), True, self.TEXT_COLOR
        )
        surface.blit(count_surf, count_surf.get_rect(center=box.center))

        return y + self.COUNT_BOX_HEIGHT

    def _draw_turn(self, surface: Surface, player: Player, y: float) -> float:
        text_surf: Surface = self._turn_font.render(
            f"{player.name.upper()}'S TURN", True, self.TEXT_COLOR
        )
        self._draw_disc_and_text(
            surface, player, text_surf, y, self.DISC_RADIUS * 2, self.HEADER_GAP
        )

        return max(self.DISC_RADIUS * 2, text_surf.get_height())

    def _draw_disc_and_text(
        self,
        surface: Surface,
        player: Player,
        text_surf: Surface,
        y: float,
        disc_radius: float,
        gap: float,
    ) -> None:
        disc_d: float = disc_radius * 2
        text_w: float = text_surf.get_width()
        group_w: float = disc_d + gap + text_w
        left: float = self._x + (self._width - group_w) / 2
        center_y: float = y + max(disc_d, text_surf.get_height()) / 2

        DiscView(
            color=player.color.value,
            radius=disc_radius,
        ).draw(surface, left + disc_radius, center_y)

        surface.blit(
            text_surf,
            text_surf.get_rect(midleft=(left + disc_d + gap, center_y)),
        )
