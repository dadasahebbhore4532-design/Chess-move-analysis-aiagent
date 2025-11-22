import chess
import random

class PositionalAgent:
    """Agent specialized in positional evaluation"""
    
    def __init__(self):
        self.name = "Positional Master"
        self.expertise = "Strategy & Structure"
    
    def analyze_position(self, board):
        """Evaluate positional factors"""
        analysis = []
        
        # Material count
        material = self._count_material(board)
        if material > 0:
            analysis.append(f"White has material advantage (+{material})")
        elif material < 0:
            analysis.append(f"Black has material advantage ({material})")
        else:
            analysis.append("Material is equal")
        
        # Center control
        center_squares = [chess.E4, chess.E5, chess.D4, chess.D5]
        white_center = sum(1 for sq in center_squares if board.piece_at(sq) and board.piece_at(sq).color == chess.WHITE)
        black_center = sum(1 for sq in center_squares if board.piece_at(sq) and board.piece_at(sq).color == chess.BLACK)
        
        if white_center > black_center:
            analysis.append("White controls more central squares")
        elif black_center > white_center:
            analysis.append("Black dominates the center")
        else:
            analysis.append("Center control is balanced")
        
        # King safety
        white_king_sq = board.king(chess.WHITE)
        black_king_sq = board.king(chess.BLACK)
        
        if white_king_sq and chess.square_file(white_king_sq) < 3:
            analysis.append("White king looks safe on queenside")
        elif white_king_sq and chess.square_file(white_king_sq) > 5:
            analysis.append("White king castled kingside")
        
        # Random positional advice
        advice = [
            "Focus on piece coordination and harmony",
            "Consider pawn structure improvements",
            "Look for outpost squares for knights",
            "Evaluate weak squares in opponent's camp"
        ]
        analysis.append(random.choice(advice))
        
        return {
            'agent': self.name,
            'analysis': '. '.join(analysis),
            'confidence': random.randint(80, 92)
        }
    
    def _count_material(self, board):
        """Count material difference"""
        values = {chess.PAWN: 1, chess.KNIGHT: 3, chess.BISHOP: 3, 
                 chess.ROOK: 5, chess.QUEEN: 9}
        
        white_material = sum(values.get(piece.piece_type, 0) 
                           for piece in board.piece_map().values() 
                           if piece.color == chess.WHITE)
        
        black_material = sum(values.get(piece.piece_type, 0) 
                           for piece in board.piece_map().values() 
                           if piece.color == chess.BLACK)
        
        return white_material - black_material