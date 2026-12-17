from enum import Enum

from pygame import Color


class Palette(Enum):
    BACKGROUND = Color(70, 35, 122)
    BOARD = Color(90, 55, 142)
    BOARD_BORDER_COLOR = Color(110, 75, 162)
    BORDER_LIGHTEN = Color(20, 20, 20)
    YELLOW = Color(247, 240, 82)
    RED = Color(255, 46, 0)
