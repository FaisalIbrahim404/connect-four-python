from enum import Enum
from .ui.palette import Palette


class PlayerSlot(Enum):
    FIRST = ("Player 1", Palette.YELLOW)
    SECOND = ("Player 2", Palette.RED)

    def __init__(self, default_name: str, color: Palette) -> None:
        self._default_name: str = default_name
        self._color: Palette = color

    @property
    def default_name(self) -> str:
        return self._default_name

    @property
    def color(self) -> Palette:
        return self._color


class Player:
    def __init__(self, slot: PlayerSlot, name: str | None = None) -> None:
        self._slot: PlayerSlot = slot
        self._name: str = name or slot.default_name

    @property
    def slot(self) -> PlayerSlot:
        return self._slot

    @property
    def name(self) -> str:
        return self._name

    @property
    def color(self) -> Palette:
        return self._slot.color

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Player):
            return NotImplemented
        return self._slot is other._slot

    def __hash__(self) -> int:
        return hash(self._slot)

    def __repr__(self) -> str:
        # !r applies repr(), so the name is shown quoted: 'Player 1'
        return f"Player({self._slot.name}, {self._name!r})"

    @classmethod
    def create_pair(cls) -> tuple["Player", "Player"]:
        return cls(PlayerSlot.FIRST), cls(PlayerSlot.SECOND)
