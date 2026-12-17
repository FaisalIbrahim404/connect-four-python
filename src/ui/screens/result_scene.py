from collections.abc import Callable

from pygame import Color, Rect, Surface
from pygame.font import Font

from .scene import Scene
from .scene_id import SceneId
from ..game_event import GameEvent, GoToEvent, MouseClick
from ..components.scoreboard_view import ScoreboardView
from ..components.button_view import ButtonView
from ..components.disc_view import DiscView
from ...app_context import AppContext, RoundResult
from ...settings import ViewSettings


class ResultScene(Scene):
    """Round outcome: running tally, who won this round, and next actions.

    Centered column, no board. PLAY AGAIN keeps scores and starts a new
    round; RESET clears scores and starts a fresh match; MENU leaves.
    """

    PANEL_WIDTH: float = 460.0
    WINNER_GAP: float = 40.0
    BUTTON_GAP: float = 32.0
    BUTTON_ROW_GAP: float = 24.0
    BUTTON_HEIGHT: float = 64.0
    WINNER_SIZE: int = 44
    WINNER_DISC_RADIUS: float = 14.0
    HEADER_GAP: float = 12.0
    TEXT_COLOR: Color = Color(255, 255, 255)

    def __init__(self, ctx: AppContext, emit: Callable[[GameEvent], None]) -> None:
        self._ctx: AppContext = ctx
        self._emit: Callable[[GameEvent], None] = emit

        self._panel_x: float = (ViewSettings.SCREEN_WIDTH - self.PANEL_WIDTH) / 2
        self._scoreboard_view: ScoreboardView = ScoreboardView(
            self._panel_x, ViewSettings.BOARD_HEIGHT_OFFSET, self.PANEL_WIDTH
        )
        self._winner_font: Font = Font(None, self.WINNER_SIZE)

        self._play_button: ButtonView = ButtonView(
            Rect(0, 0, 0, 0), "PLAY AGAIN", lambda: self._emit(GoToEvent(SceneId.GAME))
        )
        self._reset_button: ButtonView = ButtonView(
            Rect(0, 0, 0, 0), "RESET", self._reset
        )
        self._menu_button: ButtonView = ButtonView(
            Rect(0, 0, 0, 0), "MENU", lambda: self._emit(GoToEvent(SceneId.MENU))
        )
        super().__init__(SceneId.RESULT)

    def handle_event(self, event: GameEvent) -> None:
        match event:
            case MouseClick(x=x, y=y):
                self._mouse_click_event(x, y)
            case _:
                pass

    def update(self, dt: float) -> None:
        pass

    def draw(self, surface: Surface) -> None:
        ctx: AppContext = self._ctx
        self._scoreboard_view.draw(surface, ctx.players, ctx.win_counts, None)

        y: float = self._scoreboard_view.bottom + self.WINNER_GAP
        result: RoundResult | None = ctx.last_result
        if result is not None:
            y = self._draw_winner_line(surface, result, y)

        play_rect = Rect(
            self._panel_x, y + self.BUTTON_GAP, self.PANEL_WIDTH, self.BUTTON_HEIGHT
        )
        half_width: float = (self.PANEL_WIDTH - self.BUTTON_ROW_GAP) / 2
        row_y: float = play_rect.bottom + self.BUTTON_ROW_GAP

        self._play_button.rect = play_rect
        self._reset_button.rect = Rect(
            self._panel_x, row_y, half_width, self.BUTTON_HEIGHT
        )
        self._menu_button.rect = Rect(
            self._panel_x + half_width + self.BUTTON_ROW_GAP,
            row_y,
            half_width,
            self.BUTTON_HEIGHT,
        )

        self._play_button.draw(surface)
        self._reset_button.draw(surface)
        self._menu_button.draw(surface)

    def _draw_winner_line(
        self, surface: Surface, result: RoundResult, y: float
    ) -> float:
        if result.is_tie:
            text: Surface = self._winner_font.render("DRAW", True, self.TEXT_COLOR)
            surface.blit(
                text,
                text.get_rect(
                    center=(
                        self._panel_x + self.PANEL_WIDTH / 2,
                        y + text.get_height() / 2,
                    )
                ),
            )
            return y + text.get_height()

        winner = result.winner
        if winner is None:
            return 0
        text = self._winner_font.render(
            f"{winner.name.upper()} WINS THIS ROUND", True, self.TEXT_COLOR
        )
        disc_d: float = self.WINNER_DISC_RADIUS * 2
        group_w: float = disc_d + self.HEADER_GAP + text.get_width()
        left: float = self._panel_x + (self.PANEL_WIDTH - group_w) / 2
        center_y: float = y + max(disc_d, text.get_height()) / 2

        DiscView(color=winner.color.value, radius=self.WINNER_DISC_RADIUS).draw(
            surface, left + self.WINNER_DISC_RADIUS, center_y
        )
        surface.blit(
            text, text.get_rect(midleft=(left + disc_d + self.HEADER_GAP, center_y))
        )
        return y + max(disc_d, text.get_height())

    def _mouse_click_event(self, x: int, y: int) -> None:
        if self._play_button.handle_click(x, y):
            return
        if self._reset_button.handle_click(x, y):
            return
        self._menu_button.handle_click(x, y)

    def _reset(self) -> None:
        self._ctx.clear_result()
        self._emit(GoToEvent(SceneId.GAME))
