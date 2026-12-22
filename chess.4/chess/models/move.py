from dataclasses import dataclass, field
from chess.models.enums import MoveType, PieceColor
from chess.models.piece import Piece
from chess.models.position import Position

@dataclass
class Move:
    piece: Piece
    start_position: Position
    end_position: Position
    captured_piece: Piece | None = None
    move_type: MoveType = MoveType.NORMAL
    promotion_piece: type[Piece] | None = None
    board: object | None = field(default=None, repr=False, compare=False)
    state: object | None = field(default=None, repr=False, compare=False)
    _board_before: object | None = field(default=None, init=False, repr=False, compare=False)
    _state_before: dict | None = field(default=None, init=False, repr=False, compare=False)
    _captured_position: Position | None = field(default=None, init=False, repr=False, compare=False)
    _rook_before: tuple | None = field(default=None, init=False, repr=False, compare=False)

    def execute(self) -> None:
        """Apply this move and retain enough information to undo it exactly."""
        if self.board is None or self.state is None:
            raise ValueError("Move.execute requires board and state references.")
        from chess.models.king import King
        from chess.models.rook import Rook
        from chess.models.pawn import Pawn
        b, s = self.board, self.state
        if b.get_piece(self.start_position) is not self.piece:
            raise ValueError("The moving piece is not on the start square.")
        self._board_before = b.snapshot()
        self._state_before = {
            "current_player": s.current_player,
            "castling_rights": dict(s.castling_rights),
            "en_passant_target": s.en_passant_target,
            "halfmove_counter": s.halfmove_counter,
            "fullmove_number": s.fullmove_number,
            "status": s.status,
        }
        target_piece = b.get_piece(self.end_position)
        self.captured_piece = target_piece
        self._captured_position = self.end_position
        if self.move_type is MoveType.EN_PASSANT:
            direction = -1 if self.piece.color is PieceColor.WHITE else 1
            self._captured_position = Position(self.end_position.row-direction, self.end_position.col)
            self.captured_piece = b.remove_piece(self._captured_position)
        if self.move_type is MoveType.CASTLING:
            row = self.start_position.row
            kingside = self.end_position.col > self.start_position.col
            rook_start = Position(row, 7 if kingside else 0)
            rook_end = Position(row, 5 if kingside else 3)
            rook = b.get_piece(rook_start)
            self._rook_before = (rook, rook_start, rook_end)
            if not isinstance(rook, Rook):
                raise ValueError("Castling rook is missing.")
            b.relocate_piece(rook_start, rook_end)
        if target_piece is not None:
            b.remove_piece(self.end_position)
        b.relocate_piece(self.start_position, self.end_position)
        if self.move_type is MoveType.PROMOTION:
            if self.promotion_piece is None:
                from chess.models.queen import Queen
                self.promotion_piece = Queen
            promoted = self.promotion_piece(self.piece.color, self.end_position)
            b.remove_piece(self.end_position)
            b.place_piece(promoted, self.end_position)

        rights = dict(s.castling_rights)
        if isinstance(self.piece, King):
            rights[self.piece.color] = (False, False)
        if isinstance(self.piece, Rook):
            home_row = 7 if self.piece.color is PieceColor.WHITE else 0
            if self.start_position == Position(home_row, 0):
                k,q=rights[self.piece.color]; rights[self.piece.color]=(k,False)
            elif self.start_position == Position(home_row, 7):
                k,q=rights[self.piece.color]; rights[self.piece.color]=(False,q)
        if isinstance(self.captured_piece, Rook):
            color=self.captured_piece.color
            home_row=7 if color is PieceColor.WHITE else 0
            if self._captured_position == Position(home_row,0):
                k,q=rights[color]; rights[color]=(k,False)
            elif self._captured_position == Position(home_row,7):
                k,q=rights[color]; rights[color]=(False,q)
        s.castling_rights=rights
        s.en_passant_target=None
        if isinstance(self.piece, Pawn) and abs(self.end_position.row-self.start_position.row)==2:
            s.en_passant_target=Position((self.end_position.row+self.start_position.row)//2,self.start_position.col)
        s.halfmove_counter=0 if isinstance(self.piece,Pawn) or self.captured_piece else s.halfmove_counter+1
        if self.piece.color is PieceColor.BLACK:
            s.fullmove_number+=1
        s.current_player=PieceColor.BLACK if self.piece.color is PieceColor.WHITE else PieceColor.WHITE

    def undo(self) -> None:
        """Restore board and all game-state fields captured by execute()."""
        if self.board is None or self._board_before is None or self._state_before is None:
            raise ValueError("There is no executed move to undo.")
        self.board.restore(self._board_before)
        for name,value in self._state_before.items():
            setattr(self.state,name,value)
        self._board_before=None
        self._state_before=None
