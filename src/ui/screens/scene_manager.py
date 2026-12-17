from pygame import Surface
from collections.abc import Callable, Mapping

from .scene import Scene
from .scene_id import SceneId
from ..game_event import GameEvent

SceneFactory = Callable[[], Scene]


class SceneManager:
    def __init__(self, factories: Mapping[SceneId, SceneFactory]) -> None:
        self._factories = factories
        self._stack: list[Scene] = []

    @property
    def top(self) -> Scene | None:
        return self._stack[-1] if self._stack else None

    def push(self, scene_id: SceneId) -> None:
        scene: Scene = self._create(scene_id)
        self._push(scene)

    def _push(self, scene: Scene) -> None:
        if self.top is not None:
            self.top.on_pause()

        self._stack.append(scene)
        scene.on_enter()

    def pop(self) -> bool:
        if len(self._stack) <= 1:
            return False
        self._stack.pop().on_exit()
        self._stack[-1].on_resume()
        return True

    def replace(self, scene_id: SceneId) -> None:
        scene = self._create(scene_id)
        if not self._stack:
            self._push(scene)
            return
        self._stack[-1].on_exit()

        self._stack[-1] = scene
        scene.on_enter()

    def pop_to(self, scene_id: SceneId) -> bool:
        if not any(scene.id == scene_id for scene in self._stack):
            return False
        while self.top is not None and self.top.id != scene_id:
            self.pop()
        return True

    def _create(self, scene_id: SceneId) -> Scene:
        factory = self._factories.get(scene_id)
        if factory is None:
            raise ValueError(f"No scene factory registered for {scene_id!r}")
        return factory()

    def shutdown(self) -> None:
        """Fire on_exit top-down and empty the stack."""
        while self._stack:
            self._stack.pop().on_exit()

    def handle_event(self, event: GameEvent) -> None:
        if self.top is not None:
            self.top.handle_event(event)

    def update(self, dt: float) -> None:
        if self.top is not None:
            self.top.update(dt)

    def draw(self, surface: Surface) -> None:
        if self.top is not None:
            self.top.draw(surface)
