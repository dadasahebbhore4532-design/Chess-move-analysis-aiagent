import os
from typing import Dict, Any, List, Tuple

import chess

from tools import material_balance, simple_static_eval
from config import GEMINI_API_KEY


class PositionAnalysisAgent:
    """Analyze positional features using chess heuristics."""

    def __init__(self):
        self.role = "Chess Position Evaluator"
        self.backstory = "Expert analyst with 20+ years evaluating positions"

    def analyze(self, fen: str) -> Dict[str, Any]:
        board = chess.Board(fen)
        analysis = {}
        analysis['material'] = material_balance(board)
        # pawn structure basics
        pawns = [sq for sq, p in board.piece_map().items() if p.piece_type == chess.PAWN]
        analysis['pawn_count'] = len(pawns)
        # king safety: count attackers near king
        wk = board.king(chess.WHITE)
        bk = board.king(chess.BLACK)
        analysis['white_king_square'] = wk
        analysis['black_king_square'] = bk
        # center control
        center_squares = [chess.E4, chess.D4, chess.E5, chess.D5]
        white_center = sum(1 for s in center_squares if board.is_attacked_by(chess.WHITE, s))
        black_center = sum(1 for s in center_squares if board.is_attacked_by(chess.BLACK, s))
        analysis['center_control'] = white_center - black_center
        # mobility estimate
        analysis['mobility'] = len(list(board.legal_moves))
        return analysis


class TacticalOpportunitiesAgent:
    """Detect tactical motifs and immediate tactics."""

    def __init__(self):
        self.role = "Tactical Combinations Specialist"
        self.backstory = "Tactical genius trained on thousands of puzzles"

    def analyze(self, fen: str) -> Dict[str, Any]:
        board = chess.Board(fen)
        res = {
            'checks': [],
            'captures': [],
            'hanging_pieces': [],
        }
        # check moves that give check or capture
        for move in board.legal_moves:
            if board.is_capture(move):
                res['captures'].append(move.uci())
            # does move give check?
            board.push(move)
            if board.is_check():
                res['checks'].append(move.uci())
            board.pop()

        # hanging pieces: attacked but undefended
        for sq, piece in board.piece_map().items():
            attackers = board.attackers(not piece.color, sq)
            defenders = board.attackers(piece.color, sq)
            if attackers and not defenders:
                res['hanging_pieces'].append({'square': sq, 'piece': piece.symbol()})

        return res


class StrategyRecommendationAgent:
    """Suggest candidate moves with explanations.

    Uses simple static evaluation to rank moves. If GEMINI_API_KEY present,
    it may call a language model for richer explanations (not enforced).
    """

    def __init__(self):
        self.role = "Chess Coach and Move Advisor"
        self.backstory = "Experienced chess coach who excels at explaining complex ideas simply"

    def _rank_moves(self, board: chess.Board) -> List[Tuple[chess.Move, int]]:
        scored = []
        for mv in board.legal_moves:
            board.push(mv)
            score = simple_static_eval(board)
            board.pop()
            scored.append((mv, score))
        scored.sort(key=lambda x: x[1], reverse=True)
        return scored

    def explain_move(self, fen: str, move: chess.Move, level: str = "Intermediate") -> str:
        # Basic heuristics-based explanation
        b = chess.Board(fen)
        san = b.san(move)
        explanation = f"Plays {san}."
        if b.is_capture(move):
            explanation += " It's a capture which simplifies or wins material."
        if b.is_check():
            explanation += " Gives check and forces the king to react."
        # Optionally, call LLM for richer explanation if key present
        if GEMINI_API_KEY:
            # In this example we don't call the API to avoid mandatory setup here.
            explanation += " [LLM-enhanced explanation available with GEMINI key]"
        return explanation

    def suggest(self, fen: str, top_n: int = 3, level: str = "Intermediate") -> List[Dict[str, Any]]:
        board = chess.Board(fen)
        ranked = self._rank_moves(board)[:top_n]
        recs = []
        for mv, score in ranked:
            san = board.san(mv)
            board.push(mv)
            recs.append({
                'uci': mv.uci(),
                'san': san,
                'score': score,
                'fen_after': board.fen(),
                'from_sq': mv.from_square,
                'to_sq': mv.to_square,
                'explanation': self.explain_move(fen, mv, level),
            })
            board.pop()
        return recs
