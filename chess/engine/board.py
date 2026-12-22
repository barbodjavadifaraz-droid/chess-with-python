"""8x8 storage and controlled placement; no chess move validation here."""

from chess.models.position import Position
from chess.models.piece import Piece
from chess.models.enums import PieceColor
from chess.models.rook import Rook
from chess.models.king import King
from chess.models.queen import Queen
from chess.models.bishop import Bishop
from chess.models.knight import Knight
from chess.models.pawn import Pawn


class Board:
    def __init__(self) -> None:
        self.__grid: list[list[Piece | None]] = [[None for _ in range(8)] for _ in range(8)]

    @property
    def dimensions(self) -> tuple[int, int]:
        return (8, 8)

    @staticmethod
    def is_inside_board(position: Position) -> bool:
        return isinstance(position, Position) and 0 <= position.row < 8 and 0 <= position.col < 8

    def _check(self, position: Position) -> None:
        if not self.is_inside_board(position):
            raise ValueError("Invalid board position; use Position(row, col) with 0..7.")

    def get_piece(self, position: Position) -> Piece | None:
        self._check(position)
        return self.__grid[position.row][position.col]

    def is_empty(self, position: Position) -> bool:
        return self.get_piece(position) is None

    def place_piece(self, piece: Piece, position: Position) -> None:
        self._check(position)
        if not isinstance(piece, Piece) or not self.is_empty(position):
            raise ValueError("Expected a Piece and an empty destination.")
        if any(cell is piece for row in self.__grid for cell in row):
            raise ValueError("Piece is already on this board; use relocate_piece.")
        self.__grid[position.row][position.col] = piece
        piece._set_position(position)

    def remove_piece(self, position: Position) -> Piece | None:
        self._check(position)
        piece = self.__grid[position.row][position.col]
        self.__grid[position.row][position.col] = None
        return piece

    def relocate_piece(self, start: Position, end: Position) -> Piece | None:
        """Move a piece atomically; return captured occupant. Caller validates rules."""
        self._check(start)
        self._check(end)
        piece = self.get_piece(start)
        if piece is None or start == end:
            raise ValueError("Select a piece and a different destination.")
        captured = self.get_piece(end)
        if captured is not None and (captured.color is piece.color or isinstance(captured, King)):
            raise ValueError("Cannot capture a friendly piece or a king.")
        self.__grid[start.row][start.col] = None
        self.__grid[end.row][end.col] = piece
        piece._set_position(end)
        return captured

    def clear(self) -> None:
        self.__grid = [[None for _ in range(8)] for _ in range(8)]

    def setup_board(self) -> None:
        self.clear()
        back_rank = (Rook, Knight, Bishop, Queen, King, Bishop, Knight, Rook)
        for color, back_row, pawn_row in ((PieceColor.BLACK, 0, 1), (PieceColor.WHITE, 7, 6)):
            for col, piece_type in enumerate(back_rank):
                self.place_piece(piece_type(color, Position(back_row, col)), Position(back_row, col))
                self.place_piece(Pawn(color, Position(pawn_row, col)), Position(pawn_row, col))


    def pieces(self) -> tuple[Piece, ...]:
        """Return all pieces currently on the board."""
        return tuple(piece for row in self.__grid for piece in row if piece is not None)

    def find_king(self, color: PieceColor) -> Position | None:
        from chess.models.king import King
        for row in range(8):
            for col in range(8):
                piece = self.__grid[row][col]
                if isinstance(piece, King) and piece.color is color:
                    return Position(row, col)
        return None

    def snapshot(self) -> list[list[Piece | None]]:
        """Internal transaction snapshot; piece positions are restored too."""
        return [row[:] for row in self.__grid]

    def restore(self, snapshot: list[list[Piece | None]]) -> None:
        self.__grid = [row[:] for row in snapshot]
        for row in range(8):
            for col in range(8):
                piece = self.__grid[row][col]
                if piece is not None:
                    piece._set_position(Position(row, col))
