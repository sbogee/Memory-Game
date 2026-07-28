from enum import Enum

class State(Enum):
    IDLE = 1
    FIRST_FLIPPED = 2
    SECOND_FLIPPED = 3
    CHECKING = 4
    GAME_OVER = 5