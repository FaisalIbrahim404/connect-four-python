import pygame
from collections.abc import Callable
from pygame import Surface

from .palette import Palette
from .game_event import MouseClick, GameEvent, QuitEvent
from ..settings import ViewSettings


class Renderer:
    """The pygame boundary: window, clock, event pump, present."""

    def __init__(self) -> None:
        pygame.init()
        pygame.display.set_caption("Connect Four")
        self._screen: Surface = pygame.display.set_mode(
            (ViewSettings.SCREEN_WIDTH, ViewSettings.SCREEN_HEIGHT),
            pygame.SCALED,
        )
        self._clock: pygame.time.Clock = pygame.time.Clock()

    @property
    def surface(self) -> Surface:
        return self._screen

    def handle_events(self, on_event: Callable[[GameEvent], None]) -> None:
        for event in pygame.event.get():
            match event.type:
                case pygame.QUIT:
                    on_event(QuitEvent())

                case pygame.KEYDOWN if event.key == pygame.K_ESCAPE:
                    on_event(QuitEvent())

                case pygame.MOUSEBUTTONDOWN if event.button == 1:
                    on_event(MouseClick(event.pos[0], event.pos[1]))
                case _:
                    pass

    def begin_frame(self) -> None:
        self._screen.fill(Palette.BACKGROUND.value)

    def present(self) -> None:
        pygame.display.flip()

    def tick(self) -> float:
        """Cap to 60 FPS and return delta time in seconds."""
        return self._clock.tick(60) / 1000.0

    def close(self) -> None:
        pygame.quit()
