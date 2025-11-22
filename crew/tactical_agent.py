import chess
import random

class TacticalAgent:
    """Agent specialized in finding tactical opportunities"""
    
    def __init__(self):
        self.name = "Tactical Scout"
        self.expertise = "Tactics & Combinations"
    
    def analyze_position(self, board):
        """Find tactical opportunities in position"""
        tactics = []
        
        # Check for checks
        if board.is_check():
            tactics.append("King is in check - must respond immediately!")
        
        # Look for captures
        captures = [move for move in board.legal_moves if board.is_capture(move)]
        if captures:
            tactics.append(f"Found {len(captures)} possible captures")
        
        # Look for checks
        checks = []
        for move in board.legal_moves:
            board.push(move)
            if board.is_check():
                checks.append(board.san(move))
            board.pop()
        
        if checks:
            tactics.append(f"Checking moves available: {', '.join(checks[:3])}")
        
        # Random tactical insight
        insights = [
            "Look for knight forks and discovered attacks",
            "Check for pin and skewer opportunities", 
            "Consider sacrificial combinations",
            "Watch for back-rank weaknesses"
        ]
        tactics.append(random.choice(insights))
        
        return {
            'agent': self.name,
            'analysis': '. '.join(tactics) if tactics else "No immediate tactical threats found.",
            'confidence': random.randint(75, 95)
        }