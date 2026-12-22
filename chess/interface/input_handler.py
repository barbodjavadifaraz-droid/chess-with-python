from chess.engine.board import Board
from chess.interface.console_renderer import render_board
from chess.models.enums import PieceColor
from chess.models.position import Position
from chess.models.rook import Rook
from chess.models.pawn import Pawn


def parse_square(text: str) -> Position:
    square = text.strip().lower()
    if len(square) != 2 or square[0] not in "abcdefgh" or square[1] not in "12345678":
        raise ValueError("Enter a square such as d4 (file a-h, rank 1-8).")
    return Position(8 - int(square[1]), ord(square[0]) - ord("a"))


def run_rook_interaction() -> None:
    print("Rook demonstration: white R on d4, friendly P on d6, enemy p on f4.")
    board = Board()
    rook = Rook(PieceColor.WHITE, parse_square("d4"))
    board.place_piece(rook, rook.position)
    board.place_piece(Pawn(PieceColor.WHITE, parse_square("d6")), parse_square("d6"))
    board.place_piece(Pawn(PieceColor.BLACK, parse_square("f4")), parse_square("f4"))
    while True:
        print(render_board(board))
        destinations = rook.get_valid_moves(board)
        print("Available rook moves:", ", ".join(map(str, destinations)))
        answer = input("Enter destination (e.g. f4), or q to return: ").strip()
        if answer.lower() == "q":
            return
        try:
            target = parse_square(answer)
            if target not in destinations:
                print("Invalid rook move: blocked, diagonal, current square, or outside range.")
                continue
            captured = board.relocate_piece(rook.position, target)
            print(f"Moved to {target}." + (f" Captured {captured.get_symbol()}." if captured else ""))
        except ValueError as error:
            print(f"Invalid input: {error}")
