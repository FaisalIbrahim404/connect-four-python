from pygame import Color, Surface, draw

from ..palette import Palette

from ...settings import ViewSettings


class DiscView:
    """A single colored disc rendered as a filled circle."""

    def __init__(
        self,
        color: Color,
        radius: float = ViewSettings.DISC_RADIUS,
        border: bool = True,
        border_color: Color | None = None,
    ) -> None:
        self._color: Color = color
        self._radius: float = radius
        self._border: bool = border
        self._border_color = border_color or color + Palette.BORDER_LIGHTEN.value

    def draw(self, surface: Surface, x: float, y: float) -> None:
        if self._border:
            self._draw_border(surface, x, y)
        self._draw_body(surface, x, y)

    def _draw_body(self, surface: Surface, x: float, y: float) -> None:
        border_width: int = ViewSettings.DISC_BORDER
        radius: float = self._radius - (border_width if self._border else 0)
        draw.circle(surface, self._color, (x, y), radius)

    def _draw_border(self, surface: Surface, x: float, y: float) -> None:
        draw.circle(
            surface, self._border_color, (x, y), self._radius, ViewSettings.DISC_BORDER
        )


class DiscPlaceholderView(DiscView):
    def __init__(self) -> None:
        super().__init__(
            Palette.BACKGROUND.value,
            radius=ViewSettings.DISC_PLACEHOLDER_RADIUS,
            border_color=Palette.BOARD_BORDER_COLOR.value,
        )
