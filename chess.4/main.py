from chess.engine.game import ChessGame
from chess.interface.console_renderer import render_board
from chess.interface.input_handler import parse_square


def main():
    game = ChessGame()
    game.start()
    print("Chess — enter moves like e2 e4. Type 'undo' or 'quit'.")
    while True:
        print(render_board(game.board))
        print("Turn:", game.state.current_player.name, "| Status:", game.state.status.name)
        command = input("Move: ").strip().lower()
        if command in ("q", "quit", "exit"):
            break
        if command == "undo":
            try:
                game.undo_move()
            except ValueError as error:
                print(error)
            continue
        try:
            parts = command.split()
            if len(parts) != 2:
                raise ValueError("Use two squares, e.g. e2 e4.")
            game.make_move(parse_square(parts[0]), parse_square(parts[1]))
        except ValueError as error:
            print("Invalid move:", error)


if __name__ == "__main__":
    main()
