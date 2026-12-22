"""Row 0 is Black's back rank; column 0 is file a."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Position:
    row: int
    col: int

    def __post_init__(self) -> None:
        if type(self.row) is not int or type(self.col) is not int or not (0 <= self.row < 8 and 0 <= self.col < 8):
            raise ValueError("Row and column must be integers from 0 to 7.")

    def __str__(self) -> str:
        return f"{chr(ord('a') + self.col)}{8 - self.row}"
