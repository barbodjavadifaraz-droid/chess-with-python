from __future__ import annotations
"""Abstract shared piece contract."""

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING
from chess.models.enums import PieceColor
from chess.models.position import Position

if TYPE_CHECKING:
    from chess.engine.board import Board


class Piece(ABC):
    """Pieces return pseudo-legal moves; the rules engine checks king safety."""

    def __init__(self, color: PieceColor, position: Position) -> None:
        self.color = color
        self._position = position

    @property
    def position(self) -> Position:
        return self._position

    def move_to(self, position: Position) -> None:
        """Relocation must go through Board.relocate_piece for consistency."""
        raise RuntimeError("Use Board.relocate_piece to keep the grid synchronized.")

    def _set_position(self, position: Position) -> None:
        self._position = position

    @abstractmethod
    def get_valid_moves(self, board: Board) -> list[Position]:
        """Return movement destinations without checking own king's safety."""

    @abstractmethod
    def get_symbol(self) -> str:
        """Return a case-sensitive single-letter symbol."""

    def _colored_symbol(self, letter: str) -> str:
        """Return a Unicode chess-piece glyph instead of a letter.

        White pieces use the outlined white chess symbols; black pieces use
        the filled black chess symbols. These are standard Unicode characters
        and do not require an additional package.
        """
        glyphs = {
            "k": ("♔", "♚"),
            "q": ("♕", "♛"),
            "r": ("♖", "♜"),
            "b": ("♗", "♝"),
            "n": ("♘", "♞"),
            "p": ("♙", "♟"),
        }
        pair = glyphs.get(letter.lower())
        if pair is None:
            raise ValueError(f"Unknown chess piece: {letter!r}")
        return pair[0] if self.color is PieceColor.WHITE else pair[1]

