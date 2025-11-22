import chess
import random

class OpeningAgent:
    """Agent specialized in opening theory and principles"""
    
    def __init__(self):
        self.name = "Opening Master"
        self.expertise = "Opening Theory & Principles"
    
    def analyze_position(self, board):
        """Analyze opening aspects of position"""
        analysis = []
        
        # Check move count
        move_count = len(board.move_stack)
        
        if move_count < 10:
            analysis.append("Still in opening phase")
            
            # Opening principles
            principles = [
                "Control the center with pawns and pieces",
                "Develop knights before bishops",
                "Castle early for king safety",
                "Don't move the same piece twice without reason"
            ]
            analysis.append(random.choice(principles))
            
        elif move_count < 20:
            analysis.append("Transitioning to middlegame")
        else:
            analysis.append("Past opening phase")
        
        # Check development
        developed_pieces = 0
        for square in [chess.B1, chess.G1, chess.C1, chess.F1]:  # White pieces
            piece = board.piece_at(square)
            if not piece or piece.piece_type == chess.KING:
                developed_pieces += 1
        
        if developed_pieces > 2:
            analysis.append("Good piece development for White")
        else:
            analysis.append("White needs more development")
        
        # Random opening advice
        advice = [
            "Focus on rapid development over material",
            "Control key central squares",
            "Prepare for tactical complications",
            "Consider pawn breaks in the center"
        ]
        analysis.append(random.choice(advice))
        
        return {
            'agent': self.name,
            'analysis': '. '.join(analysis),
            'confidence': random.randint(85, 95)
        }