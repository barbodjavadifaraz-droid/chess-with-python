import unittest
from chess.engine.game import ChessGame
from chess.models.position import Position
from chess.models.enums import GameStatus
from chess.models.pawn import Pawn
from chess.models.queen import Queen
from chess.models.king import King
from chess.models.enums import PieceColor

def sq(text):
    return Position(8-int(text[1]), ord(text[0])-97)

class ChessProjectTests(unittest.TestCase):
    def test_opening_and_undo(self):
        game=ChessGame(); game.start()
        for a,b in [('e2','e4'),('e7','e5'),('g1','f3')]: game.make_move(sq(a),sq(b))
        self.assertEqual(len(game.history.list_moves()),3)
        game.undo_move()
        self.assertIsNotNone(game.board.get_piece(sq('g1')))

    def test_checkmate(self):
        game=ChessGame(); game.start()
        for a,b in [('f2','f3'),('e7','e5'),('g2','g4'),('d8','h4')]: game.make_move(sq(a),sq(b))
        self.assertEqual(game.state.status,GameStatus.CHECKMATE)

    def test_en_passant(self):
        game=ChessGame(); game.start()
        for a,b in [('e2','e4'),('a7','a6'),('e4','e5'),('d7','d5')]: game.make_move(sq(a),sq(b))
        game.make_move(sq('e5'),sq('d6'))
        self.assertIsNone(game.board.get_piece(sq('d5')))
        game.undo_move()
        self.assertIsInstance(game.board.get_piece(sq('d5')),Pawn)

    def test_promotion(self):
        game=ChessGame(); game.board.clear()
        game.board.place_piece(King(PieceColor.WHITE,sq('e1')),sq('e1'))
        game.board.place_piece(King(PieceColor.BLACK,sq('e8')),sq('e8'))
        game.board.place_piece(Pawn(PieceColor.WHITE,sq('a7')),sq('a7'))
        game.state.current_player=PieceColor.WHITE
        game.state.castling_rights={PieceColor.WHITE:(False,False),PieceColor.BLACK:(False,False)}
        game.state.status=GameStatus.IN_PROGRESS
        game.make_move(sq('a7'),sq('a8'))
        self.assertIsInstance(game.board.get_piece(sq('a8')),Queen)
        game.undo_move()
        self.assertIsInstance(game.board.get_piece(sq('a7')),Pawn)

if __name__=='__main__': unittest.main()
