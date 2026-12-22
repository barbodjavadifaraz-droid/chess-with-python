from chess.models.move import Move


class MoveHistory:
    def __init__(self) -> None:
        self._moves: list[Move] = []

    def record(self, move: Move) -> None:
        self._moves.append(move)

    def list_moves(self) -> tuple[Move, ...]:
        return tuple(self._moves)

    def clear(self) -> None:
        self._moves.clear()
