from chess.engine.board import Board
from chess.engine.game_state import GameState
from chess.engine.move_validator import MoveValidator
from chess.models.enums import GameStatus, PieceColor
from chess.models.position import Position
from chess.models.king import King

class GameStatusChecker:
    """Determines check, checkmate, stalemate and basic automatic draws."""

    def __init__(self) -> None:
        self.validator=MoveValidator()

    def _has_legal_move(self, board: Board, state: GameState) -> bool:
        for piece in board.pieces():
            if piece.color is not state.current_player: continue
            for row in range(8):
                for col in range(8):
                    target=Position(row,col)
                    if self.validator.is_legal_move(board,state,piece.position,target):
                        return True
        return False

    @staticmethod
    def _insufficient_material(board: Board) -> bool:
        pieces=[p for p in board.pieces() if not isinstance(p,King)]
        if not pieces: return True
        if len(pieces)==1 and type(pieces[0]).__name__ in ("Bishop","Knight"): return True
        if pieces and all(type(p).__name__=="Bishop" for p in pieces):
            squares={(p.position.row+p.position.col)%2 for p in pieces}
            return len(squares)==1
        return False

    def evaluate(self, board: Board, state: GameState) -> GameStatus:
        if self._insufficient_material(board):
            return GameStatus.DRAW
        in_check=self.validator.in_check(board,state.current_player)
        if not self._has_legal_move(board,state):
            return GameStatus.CHECKMATE if in_check else GameStatus.STALEMATE
        if state.halfmove_counter>=100:
            return GameStatus.DRAW
        return GameStatus.CHECK if in_check else GameStatus.IN_PROGRESS
