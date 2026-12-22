from __future__ import annotations
"""Complete reference piece for students."""

from typing import TYPE_CHECKING
from chess.models.piece import Piece
from chess.models.position import Position

if TYPE_CHECKING:
    from chess.engine.board import Board


class Rook(Piece):
    """Scan straight lines until an edge or another piece.

    Inheriting Piece lets callers use the same get_valid_moves interface for
    different pieces (polymorphism). The rules engine checks king safety.
    """

    def get_symbol(self) -> str:
        return self._colored_symbol("r")

    def get_valid_moves(self, board: Board) -> list[Position]:
        """Scan four directions; include an enemy capture, then stop."""
        if board.get_piece(self.position) is not self:
            raise ValueError("Rook must be placed on this board before finding moves.")
        destinations: list[Position] = []
        for row_step, col_step in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            row = self.position.row + row_step
            col = self.position.col + col_step
            while 0 <= row < 8 and 0 <= col < 8:
                square = Position(row, col)
                occupant = board.get_piece(square)
                if occupant is None:
                    destinations.append(square)
                else:
                    # A king is never a direct capture destination.
                    from chess.models.king import King
                    if occupant.color is not self.color and not isinstance(occupant, King):
                        destinations.append(square)
                    break
                row += row_step
                col += col_step
        return destinations

