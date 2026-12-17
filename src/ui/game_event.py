from dataclasses import dataclass
from .screens.scene_id import SceneId


@dataclass(frozen=True)
class MouseClick:
    x: int
    y: int


@dataclass(frozen=True)
class QuitEvent:
    pass


@dataclass(frozen=True)
class ResetEvent:
    pass


@dataclass(frozen=True)
class GoToEvent:
    scene_id: SceneId


type GameEvent = (MouseClick | QuitEvent | GoToEvent | ResetEvent)
