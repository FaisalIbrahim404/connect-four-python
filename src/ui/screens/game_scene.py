from collections.abc import Callable
from pygame import Surface, Rect

from .scene import Scene
from .scene_id import SceneId
from ..game_event import GameEvent, MouseClick, GoToEvent, ResetEvent
from ...app_context import AppContext, RoundResult
from ...settings import ViewSettings
from ...board import Board

# Components
from ..components.board_view import BoardView
from ..components.scoreboard_view import ScoreboardView
from ..components.button_view import ButtonView


class GameScene(Scene):
    def __init__(self, ctx: AppContext, emit: Callable[[GameEvent], None]) -> None:
        self._ctx: AppContext = ctx
        self._board: Board = Board()
        self._board_view: BoardView = BoardView(self._board)
        self._panel_x: float = (
            ViewSettings.BOARD_WIDTH_OFFSET * 2 + ViewSettings.BOARD_WIDTH
        )
        self._panel_width: float = (
            ViewSettings.SCREEN_WIDTH - self._panel_x - ViewSettings.BOARD_WIDTH_OFFSET
        )
        self._scoreboard_view: ScoreboardView = ScoreboardView(
            self._panel_x,
            ViewSettings.BOARD_HEIGHT_OFFSET,
            self._panel_width,
        )
        self._emit: Callable[[GameEvent], None] = emit
        self._player1, self._player2 = ctx.players
        self._turn: bool = False
        self._menu_button: ButtonView = ButtonView(
            Rect(0, 0, 0, 0), "MENU", lambda: self._emit(GoToEvent(SceneId.MENU))
        )
        self._reset_button: ButtonView = ButtonView(
            Rect(0, 0, 0, 0), "RESET", lambda: self._emit(ResetEvent())
        )
        super().__init__(SceneId.GAME)

    def handle_event(self, event: GameEvent) -> None:
        match event:
            case MouseClick(x=x, y=y):
                self._mouse_click_event(x, y)

            case ResetEvent():
                self._board.clear()
                self._turn = False
                self._ctx.clear_result()

            case _:
                pass

    def update(self, dt: float) -> None:
        if (self._board.check_winner() is not None) or (self._board.is_full):
            result: RoundResult = RoundResult(self._board.check_winner())
            self._ctx.record_result(result)
            self._emit(GoToEvent(SceneId.RESULT))
            return

    def draw(self, surface: Surface) -> None:
        ctx: AppContext = self._ctx
        current_player = self._player2 if self._turn else self._player1

        self._board_view.draw(surface)
        self._scoreboard_view.draw(surface, ctx.players, ctx.win_counts, current_player)

        button_rect: Rect = Rect(
            self._panel_x,
            self._scoreboard_view.bottom + 64,
            self._panel_width,
            64,
        )

        self._menu_button.rect = button_rect
        self._reset_button.rect = button_rect.move(0, 88)

        self._menu_button.draw(surface)
        self._reset_button.draw(surface)

    def _switch_turn(self) -> None:
        self._turn = not self._turn

    def _mouse_click_event(self, x: int, y: int) -> None:
        player = self._player2 if self._turn else self._player1
        col: int | None = self._board_view.column_at((x, y))

        if self._menu_button.handle_click(x, y):
            return

        if self._reset_button.handle_click(x, y):
            return

        if (col is not None) and (self._board.drop_piece(player, col)):
            self._switch_turn()
