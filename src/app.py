from enum import Enum, auto
from collections.abc import Callable, Mapping

from .app_context import AppContext

# UI
from .ui.renderer import Renderer
from .ui.game_event import GameEvent, QuitEvent, GoToEvent

# Screens
from .ui.screens.scene_id import SceneId
from .ui.screens.scene_manager import SceneManager
from .ui.screens.scene import Scene
from .ui.screens.game_scene import GameScene
from .ui.screens.menu_scene import MenuScene
from .ui.screens.result_scene import ResultScene


class AppStatus(Enum):
    IDLE = auto()
    RUNNING = auto()


class App:
    """
    Owns the pygame shell, the scene stack and the persistent context.
    Contains no game rules and no drawing.
    """

    def __init__(self) -> None:
        self._ctx: AppContext = AppContext()
        self._renderer: Renderer = Renderer()

        factories: Mapping[SceneId, Callable[[], Scene]] = {
            SceneId.GAME: lambda: GameScene(self._ctx, self._emit),
            SceneId.MENU: lambda: MenuScene(self._emit),
            SceneId.RESULT: lambda: ResultScene(self._ctx, self._emit),
        }

        self._manager: SceneManager = SceneManager(factories)
        self._status: AppStatus = AppStatus.IDLE

    def run(self) -> None:
        self._status = AppStatus.RUNNING
        self._manager.push(SceneId.MENU)

        dt: float = 0.0
        while self._status is AppStatus.RUNNING:
            self._handle_events()
            if self._status is not AppStatus.RUNNING:
                break

            self._update(dt)
            self._render()
            dt = self._tick()

        self._quit()

    def _handle_events(self) -> None:
        self._renderer.handle_events(self._emit)

    def _emit(self, event: GameEvent) -> None:
        """Bridge between the pygame shell and the active scene."""
        match event:
            case QuitEvent():
                self._status = AppStatus.IDLE

            case GoToEvent(scene_id=scene_id):
                self._manager.replace(scene_id)

            case _:
                self._manager.handle_event(event)

    def _update(self, dt: float) -> None:
        self._manager.update(dt)

    def _render(self) -> None:
        self._renderer.begin_frame()
        self._manager.draw(self._renderer.surface)
        self._renderer.present()

    def _tick(self) -> float:
        return self._renderer.tick()

    def _quit(self) -> None:
        self._manager.shutdown()
        self._renderer.close()
        self._status = AppStatus.IDLE
