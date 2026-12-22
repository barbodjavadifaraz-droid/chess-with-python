from enum import Enum, auto


class PieceColor(Enum):
    WHITE = auto()
    BLACK = auto()


class GameStatus(Enum):
    NOT_STARTED = auto()
    IN_PROGRESS = auto()
    CHECK = auto()
    CHECKMATE = auto()
    STALEMATE = auto()
    DRAW = auto()


class MoveType(Enum):
    NORMAL = auto()
    CAPTURE = auto()
    CASTLING = auto()
    EN_PASSANT = auto()
    PROMOTION = auto()
