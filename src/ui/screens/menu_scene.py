from math import sin
from collections.abc import Callable

from pygame import Color, Rect, Surface
from pygame.font import Font

from .scene import Scene
from .scene_id import SceneId
from ..game_event import GameEvent, GoToEvent, MouseClick, QuitEvent
from ..components.button_view import ButtonView
from ..components.disc_view import DiscView
from ..palette import Palette


class MenuScene(Scene):
    TITLE_SIZE: int = 110
    TITLE_GAP: float = 28.0
    SHADOW_OFFSET: int = 5
    SHADOW_COLOR: Color = Color(40, 20, 70)

    MOTIF_COUNT: int = 7
    MOTIF_SPACING: float = 46.0
    MOTIF_RADIUS: float = 14.0
    MOTIF_BOB: float = 6.0

    BUTTON_WIDTH: float = 320.0
    BUTTON_HEIGHT: float = 64.0
    BUTTON_GAP: float = 24.0
    BUTTON_SIZE: int = 32

    def __init__(self, emit: Callable[[GameEvent], None]) -> None:
        self._emit: Callable[[GameEvent], None] = emit
        self._title_font: Font = Font(None, self.TITLE_SIZE)
        self._time: float = 0.0

        self._play_button: ButtonView = ButtonView(
            Rect(0, 0, 0, 0),
            "PLAY",
            lambda: self._emit(GoToEvent(SceneId.GAME)),
            font_size=self.BUTTON_SIZE,
        )
        self._exit_button: ButtonView = ButtonView(
            Rect(0, 0, 0, 0),
            "EXIT",
            lambda: self._emit(QuitEvent()),
            font_size=self.BUTTON_SIZE,
        )
        super().__init__(SceneId.MENU)

    def handle_event(self, event: GameEvent) -> None:
        match event:
            case MouseClick(x=x, y=y):
                self._mouse_click_event(x, y)
            case _:
                pass

    def update(self, dt: float) -> None:
        self._time += dt

    def draw(self, surface: Surface) -> None:
        width: int = surface.get_width()
        height: int = surface.get_height()

        self._draw_title(surface, width, height * 0.16)
        self._draw_motif(surface, width, height * 0.34)

        x: float = (width - self.BUTTON_WIDTH) / 2
        play_rect = Rect(x, height * 0.50, self.BUTTON_WIDTH, self.BUTTON_HEIGHT)
        self._play_button.rect = play_rect
        self._exit_button.rect = play_rect.move(0, self.BUTTON_HEIGHT + self.BUTTON_GAP)

        self._play_button.draw(surface)
        self._exit_button.draw(surface)

    def _draw_title(self, surface: Surface, width: int, y: float) -> None:
        connect: Surface = self._title_font.render(
            "CONNECT", True, Palette.YELLOW.value
        )
        four: Surface = self._title_font.render("FOUR", True, Palette.RED.value)
        connect_shadow: Surface = self._title_font.render(
            "CONNECT", True, self.SHADOW_COLOR
        )
        four_shadow: Surface = self._title_font.render("FOUR", True, self.SHADOW_COLOR)

        total_w: float = connect.get_width() + self.TITLE_GAP + four.get_width()
        left: float = (width - total_w) / 2
        four_left: float = left + connect.get_width() + self.TITLE_GAP

        surface.blit(connect_shadow, (left, y + self.SHADOW_OFFSET))
        surface.blit(four_shadow, (four_left, y + self.SHADOW_OFFSET))
        surface.blit(connect, (left, y))
        surface.blit(four, (four_left, y))

    def _draw_motif(self, surface: Surface, width: int, y: float) -> None:
        span: float = (self.MOTIF_COUNT - 1) * self.MOTIF_SPACING
        start_x: float = width / 2 - span / 2
        for i in range(self.MOTIF_COUNT):
            color: Color = Palette.YELLOW.value if i % 2 == 0 else Palette.RED.value
            bob: float = sin(self._time * 2.0 + i * 0.6) * self.MOTIF_BOB
            DiscView(color=color, radius=self.MOTIF_RADIUS).draw(
                surface, start_x + i * self.MOTIF_SPACING, y + bob
            )

    def _mouse_click_event(self, x: int, y: int) -> None:
        if self._play_button.handle_click(x, y):
            return
        self._exit_button.handle_click(x, y)
