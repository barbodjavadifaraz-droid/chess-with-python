from chess.engine.board import Board
from chess.models.position import Position


def render_board(board: Board) -> str:
    lines = ["    a b c d e f g h"]
    for row in range(8):
        cells = [board.get_piece(Position(row, col)) for col in range(8)]
        lines.append(f"{8 - row}   " + " ".join(piece.get_symbol() if piece else "." for piece in cells) + f"   {8 - row}")
    return "\n".join(lines + ["    a b c d e f g h"])
