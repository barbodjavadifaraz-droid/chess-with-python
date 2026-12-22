from dataclasses import dataclass, field
from chess.models.enums import PieceColor, GameStatus
from chess.models.position import Position


@dataclass
class GameState:
    current_player: PieceColor = PieceColor.WHITE
    castling_rights: dict[PieceColor, tuple[bool, bool]] = field(default_factory=lambda: {
        PieceColor.WHITE: (True, True), PieceColor.BLACK: (True, True)
    })
    en_passant_target: Position | None = None
    halfmove_counter: int = 0
    fullmove_number: int = 1
    status: GameStatus = GameStatus.NOT_STARTED
