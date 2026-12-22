from __future__ import annotations
from typing import TYPE_CHECKING
from chess.models.piece import Piece
from chess.models.position import Position
if TYPE_CHECKING:
    from chess.engine.board import Board

class Bishop(Piece):
    def get_symbol(self) -> str:
        return self._colored_symbol("b")

    def get_valid_moves(self, board: Board) -> list[Position]:
        if board.get_piece(self.position) is not self:
            raise ValueError("Bishop must be placed on this board before finding moves.")
        moves = []
        for dr, dc in ((-1,-1),(-1,1),(1,-1),(1,1)):
            r, c = self.position.row + dr, self.position.col + dc
            while 0 <= r < 8 and 0 <= c < 8:
                target = Position(r,c)
                occupant = board.get_piece(target)
                if occupant is None:
                    moves.append(target)
                else:
                    from chess.models.king import King
                    if occupant.color is not self.color and not isinstance(occupant, King):
                        moves.append(target)
                    break
                r += dr; c += dc
        return moves
