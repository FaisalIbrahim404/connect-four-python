from abc import ABC, abstractmethod
from pygame import Surface

from .scene_id import SceneId
from ..game_event import GameEvent


class Scene(ABC):
    """The contract every screen implements — lifecycle hooks, input handling, per-frame update, and drawing. Scenes never import or instantiate one another"""

    def __init__(self, scene_id: SceneId) -> None:
        self._id = scene_id

    def on_enter(self) -> None:
        pass

    def on_pause(self) -> None:
        pass

    def on_resume(self) -> None:
        pass

    def on_exit(self) -> None:
        pass

    @property
    def id(self) -> SceneId:
        return self._id

    @abstractmethod
    def handle_event(self, event: GameEvent) -> None:
        pass

    @abstractmethod
    def update(self, dt: float) -> None:
        pass

    @abstractmethod
    def draw(self, surface: Surface) -> None:
        pass

    def __hash__(self) -> int:
        return hash(self._id)

    def __eq__(self, value: object) -> bool:
        if not isinstance(value, Scene):
            return NotImplemented
        return self._id == value.id
