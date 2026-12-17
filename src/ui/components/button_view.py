from collections.abc import Callable

from pygame import Color, Rect, Surface, draw, mouse
from pygame.font import Font

from ..palette import Palette


class ButtonView:
    BORDER: int = 2
    RADIUS: int = 12
    PRESS_OFFSET: int = 2
    TEXT_COLOR: Color = Color(255, 255, 255)
    DISABLED_TEXT: Color = Color(170, 160, 195)
    SHADE: Color = Color(15, 15, 15)

    def __init__(
        self,
        rect: Rect,
        label: str,
        on_click: Callable[[], None],
        font_size: int = 28,
        enabled: bool = True,
    ) -> None:
        self.rect: Rect = Rect(rect)
        self.enabled: bool = enabled
        self._label: str = label
        self._on_click: Callable[[], None] = on_click
        self._font: Font = Font(None, font_size)

    def contains(self, x: float, y: float) -> bool:
        return self.rect.collidepoint(x, y)

    def handle_click(self, x: float, y: float) -> bool:
        """Consume a click if it lands on an enabled button."""
        if self.enabled and self.contains(x, y):
            self._on_click()
            return True
        return False

    def draw(self, surface: Surface) -> None:
        pos = mouse.get_pos()
        hovered: bool = self.enabled and self.contains(pos[0], pos[1])
        pressed: bool = hovered and mouse.get_pressed()[0]

        fill: Color = Palette.BOARD.value
        border: Color = Palette.BOARD_BORDER_COLOR.value
        text_color: Color = self.TEXT_COLOR

        if not self.enabled:
            fill = fill - self.SHADE
            text_color = self.DISABLED_TEXT
        elif pressed:
            fill = fill - self.SHADE
        elif hovered:
            fill = fill + Palette.BORDER_LIGHTEN.value
            border = border + Palette.BORDER_LIGHTEN.value

        draw.rect(surface, fill, self.rect, border_radius=self.RADIUS)
        draw.rect(surface, border, self.rect, self.BORDER, border_radius=self.RADIUS)

        label: Surface = self._font.render(self._label, True, text_color)
        center = self.rect.center
        if pressed:
            center = (center[0], center[1] + self.PRESS_OFFSET)
        surface.blit(label, label.get_rect(center=center))
