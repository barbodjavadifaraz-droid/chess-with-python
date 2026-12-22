from chess.models.enums import PieceColor
from chess.models.piece import Piece


class Player:
    def __init__(self, name: str, color: PieceColor) -> None:
        self.name = name
        self.color = color
        self._captured_pieces: list[Piece] = []

    def add_captured_piece(self, piece: Piece) -> None:
        self._captured_pieces.append(piece)

    def get_captured_pieces(self) -> tuple[Piece, ...]:
        return tuple(self._captured_pieces)
