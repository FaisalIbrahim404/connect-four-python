from dataclasses import dataclass


@dataclass(frozen=True)
class GameRules:
    # Board Settings
    COLS: int = 7
    ROWS: int = 6
    WIN_STREAK: int = 4


@dataclass(frozen=True)
class ViewSettings:
    # Game Settings
    SCREEN_WIDTH: int = 1550
    SCREEN_HEIGHT: int = 920

    # Board Settings
    BOARD_WIDTH: float = 920
    BOARD_HEIGHT: float = 700
    BOARD_WIDTH_OFFSET: float = 64.0
    BOARD_HEIGHT_OFFSET: float = (SCREEN_HEIGHT - BOARD_HEIGHT) / 2

    # Discs Settings
    DISC_RADIUS: float = 32.0
    DISC_BORDER: int = 8
    DISC_PLACEHOLDER_RADIUS: float = DISC_RADIUS + DISC_BORDER
