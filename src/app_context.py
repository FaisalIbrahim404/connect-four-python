from dataclasses import dataclass
from types import MappingProxyType
from collections.abc import Mapping

from .player import Player, PlayerSlot


@dataclass(frozen=True)
class RoundResult:
    winner: Player | None

    @property
    def is_tie(self) -> bool:
        return self.winner is None


class AppContext:
    """Persistent session state shared across scenes.

    Holds only cross-scene data (players, scores, last result).
    Per-round state (Board, turn, animation) lives in GameScene — NOT here.
    """

    def __init__(self) -> None:
        self._players: tuple[Player, Player] = Player.create_pair()
        self._win_counts: dict[PlayerSlot, int] = {slot: 0 for slot in PlayerSlot}
        self._last_result: RoundResult | None = None

    @property
    def players(self) -> tuple[Player, Player]:
        return self._players

    @property
    def win_counts(self) -> Mapping[PlayerSlot, int]:
        return MappingProxyType(self._win_counts)

    @property
    def last_result(self) -> RoundResult | None:
        return self._last_result

    def set_players(self, player1: Player, player2: Player) -> None:
        self._players = (player1, player2)

    def record_result(self, result: RoundResult) -> None:
        self._last_result = result
        if result.winner is not None:
            self._win_counts[result.winner.slot] += 1

    def clear_result(self) -> None:
        self._win_counts = {slot: 0 for slot in PlayerSlot}
        self._last_result = None
