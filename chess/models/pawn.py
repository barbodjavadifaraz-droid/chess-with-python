from __future__ import annotations
from typing import TYPE_CHECKING
from chess.models.piece import Piece
from chess.models.position import Position
from chess.models.enums import PieceColor
if TYPE_CHECKING:
    from chess.engine.board import Board

class Pawn(Piece):
    def get_symbol(self) -> str:
        return self._colored_symbol("p")

    def get_valid_moves(self, board: Board) -> list[Position]:
        if board.get_piece(self.position) is not self:
            raise ValueError("Pawn must be placed on this board before finding moves.")
        moves=[]
        direction=-1 if self.color is PieceColor.WHITE else 1
        start_row=6 if self.color is PieceColor.WHITE else 1
        r,c=self.position.row,self.position.col
        one=Position(r+direction,c) if 0<=r+direction<8 else None
        if one and board.is_empty(one):
            moves.append(one)
            two_row=r+2*direction
            if r==start_row and board.is_empty(Position(two_row,c)):
                moves.append(Position(two_row,c))
        from chess.models.king import King
        for dc in (-1,1):
            nr,nc=r+direction,c+dc
            if 0<=nr<8 and 0<=nc<8:
                target=Position(nr,nc); occupant=board.get_piece(target)
                if occupant is not None and occupant.color is not self.color and not isinstance(occupant,King):
                    moves.append(target)
        return moves
