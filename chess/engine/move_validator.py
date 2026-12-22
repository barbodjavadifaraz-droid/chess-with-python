from chess.engine.board import Board
from chess.engine.game_state import GameState
from chess.models.position import Position
from chess.models.enums import PieceColor, MoveType
from chess.models.king import King
from chess.models.pawn import Pawn
from chess.models.rook import Rook

class MoveValidator:
    """Checks piece movement, special moves and king safety."""

    @staticmethod
    def is_square_attacked(board: Board, target: Position, by_color: PieceColor) -> bool:
        for piece in board.pieces():
            if piece.color is not by_color: continue
            r,c=piece.position.row,piece.position.col
            tr,tc=target.row,target.col
            name=type(piece).__name__
            dr,dc=tr-r,tc-c
            if name=="Pawn":
                direction=-1 if piece.color is PieceColor.WHITE else 1
                if dr==direction and abs(dc)==1: return True
            elif name=="Knight":
                if (abs(dr),abs(dc)) in ((1,2),(2,1)): return True
            elif name=="King":
                if max(abs(dr),abs(dc))==1: return True
            else:
                diagonal=abs(dr)==abs(dc) and dr!=0
                straight=(dr==0) != (dc==0)
                if (name=="Bishop" and not diagonal) or (name=="Rook" and not straight) or (name=="Queen" and not (diagonal or straight)):
                    continue
                step_r=0 if dr==0 else (1 if dr>0 else -1)
                step_c=0 if dc==0 else (1 if dc>0 else -1)
                rr,cc=r+step_r,c+step_c
                blocked=False
                while (rr,cc)!=(tr,tc):
                    if board.get_piece(Position(rr,cc)) is not None:
                        blocked=True; break
                    rr+=step_r; cc+=step_c
                if not blocked and (diagonal or straight): return True
        return False

    def in_check(self, board: Board, color: PieceColor) -> bool:
        king=board.find_king(color)
        if king is None: return True
        enemy=PieceColor.BLACK if color is PieceColor.WHITE else PieceColor.WHITE
        return self.is_square_attacked(board,king,enemy)

    def _castle_type(self, board, state, start, end):
        piece=board.get_piece(start)
        if not isinstance(piece,King) or start.row != (7 if piece.color is PieceColor.WHITE else 0) or start.col!=4:
            return None
        if end.row!=start.row or end.col not in (2,6): return None
        king_side=end.col==6
        right=state.castling_rights[piece.color][0 if king_side else 1]
        rook_pos=Position(start.row,7 if king_side else 0)
        rook=board.get_piece(rook_pos)
        if not right or not isinstance(rook,Rook) or rook.color is not piece.color: return None
        cols=range(5,7) if king_side else range(1,4)
        if any(board.get_piece(Position(start.row,c)) is not None for c in cols): return None
        enemy=PieceColor.BLACK if piece.color is PieceColor.WHITE else PieceColor.WHITE
        transit=(Position(start.row,5),Position(start.row,6)) if king_side else (Position(start.row,3),Position(start.row,2))
        if self.in_check(board,piece.color) or any(self.is_square_attacked(board,sq,enemy) for sq in transit): return None
        return MoveType.CASTLING

    def is_legal_move(self, board: Board, state: GameState, start: Position, end: Position) -> bool:
        try:
            piece=board.get_piece(start)
            if piece is None or piece.color is not state.current_player or start==end: return False
            target=board.get_piece(end)
            from chess.models.king import King
            if target is not None and (target.color is piece.color or isinstance(target,King)): return False
            move_type=None
            if isinstance(piece,King) and abs(end.col-start.col)==2 and end.row==start.row:
                move_type=self._castle_type(board,state,start,end)
                if move_type is None: return False
            else:
                moves=piece.get_valid_moves(board)
                if end not in moves:
                    if isinstance(piece,Pawn) and state.en_passant_target==end and abs(end.col-start.col)==1 and end.row-start.row==(-1 if piece.color is PieceColor.WHITE else 1):
                        captured=board.get_piece(Position(start.row,end.col))
                        if isinstance(captured,Pawn) and captured.color is not piece.color:
                            move_type=MoveType.EN_PASSANT
                        else: return False
                    else: return False
            if move_type is None:
                move_type=MoveType.CAPTURE if target is not None else MoveType.NORMAL
                if isinstance(piece,Pawn) and end.row in (0,7): move_type=MoveType.PROMOTION
            # Simulate the move transactionally, including special captures/castling.
            from chess.models.move import Move
            move=Move(piece,start,end,move_type=move_type,board=board,state=state)
            move.execute()
            safe=not self.in_check(board,piece.color)
            move.undo()
            return safe
        except (ValueError, IndexError):
            return False
