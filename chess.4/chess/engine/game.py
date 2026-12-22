from chess.engine.board import Board
from chess.engine.game_state import GameState
from chess.engine.move_validator import MoveValidator
from chess.engine.game_status import GameStatusChecker
from chess.models.enums import PieceColor, GameStatus, MoveType
from chess.models.player import Player
from chess.models.position import Position
from chess.models.move import Move
from chess.models.pawn import Pawn
from chess.models.queen import Queen
from chess.services.move_history import MoveHistory

class ChessGame:
    """Coordinates players, board, legal moves, history and game state."""

    def __init__(self, white_name: str = "White", black_name: str = "Black") -> None:
        self.players=(Player(white_name,PieceColor.WHITE),Player(black_name,PieceColor.BLACK))
        self.board=Board()
        self.state=GameState()
        self.validator=MoveValidator()
        self.status_checker=GameStatusChecker()
        self.history=MoveHistory()

    def start(self) -> None:
        self.board.setup_board()
        self.state=GameState(status=GameStatus.IN_PROGRESS)
        self.history.clear()
        for player in self.players:
            player._captured_pieces.clear()

    def restart(self) -> None:
        self.start()

    def make_move(self, start: Position, end: Position, promotion: type | None = None) -> Move:
        if self.state.status in (GameStatus.CHECKMATE,GameStatus.STALEMATE,GameStatus.DRAW):
            raise ValueError("The game has ended. Restart to play again.")
        piece=self.board.get_piece(start)
        if piece is None:
            raise ValueError("There is no piece on the starting square.")
        if not self.validator.is_legal_move(self.board,self.state,start,end):
            raise ValueError("Illegal move.")
        captured=self.board.get_piece(end)
        move_type=MoveType.CAPTURE if captured else MoveType.NORMAL
        if isinstance(piece,Pawn) and end.row in (0,7):
            move_type=MoveType.PROMOTION
            promotion=promotion or Queen
            if promotion not in (Queen,):
                from chess.models.rook import Rook
                from chess.models.bishop import Bishop
                from chess.models.knight import Knight
                if promotion not in (Rook,Bishop,Knight): raise ValueError("Promotion must be Queen, Rook, Bishop or Knight.")
        elif type(piece).__name__=="King" and abs(end.col-start.col)==2:
            move_type=MoveType.CASTLING
        elif isinstance(piece,Pawn) and start.col!=end.col and captured is None:
            move_type=MoveType.EN_PASSANT
        move=Move(piece,start,end,captured,move_type,promotion, self.board,self.state)
        mover=piece.color
        move.execute()
        if move.captured_piece is not None:
            player=self.players[0] if mover is PieceColor.WHITE else self.players[1]
            player.add_captured_piece(move.captured_piece)
        self.history.record(move)
        self.state.status=self.status_checker.evaluate(self.board,self.state)
        return move

    def undo_move(self) -> Move:
        moves=self.history.list_moves()
        if not moves: raise ValueError("There are no moves to undo.")
        move=moves[-1]
        move.undo()
        # MoveHistory intentionally exposes a read-only tuple; rebuild it.
        self.history.clear()
        for old in moves[:-1]: self.history.record(old)
        if move.captured_piece is not None:
            captured=move.captured_piece
            player=self.players[0] if captured.color is PieceColor.BLACK else self.players[1]
            if player._captured_pieces and player._captured_pieces[-1] is captured:
                player._captured_pieces.pop()
        return move
