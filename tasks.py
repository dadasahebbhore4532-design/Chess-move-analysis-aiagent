from typing import Dict, Any

import chess
from agents import PositionAnalysisAgent, TacticalOpportunitiesAgent, StrategyRecommendationAgent
from tools import simple_static_eval, basic_opening_lookup


def analyze_position(fen: str, player_level: str = "Intermediate", color: str = "White",
                     game_phase: str = "Not sure", style: str = "Balanced",
                     depth: str = "Standard", num_moves: int = 3, show_tactics: bool = True,
                     include_opening: bool = True) -> Dict[str, Any]:
    """Coordinate the three agents and return a combined analysis result."""
    pos_agent = PositionAnalysisAgent()
    tac_agent = TacticalOpportunitiesAgent()
    strat_agent = StrategyRecommendationAgent()

    position_analysis = pos_agent.analyze(fen)
    tactical = tac_agent.analyze(fen) if show_tactics else {}
    recommendations = strat_agent.suggest(fen, top_n=num_moves, level=player_level)

    evaluation = simple_static_eval.__wrapped__(None) if hasattr(simple_static_eval, '__wrapped__') else None
    # Use the static evaluator directly
    try:
        # dynamic import to avoid circulars
        from tools import simple_static_eval as sse
        from chess import Board
        evaluation = sse(Board(fen))
    except Exception:
        evaluation = None

    opening = basic_opening_lookup(fen) if include_opening else ""

    return {
        'position_analysis': position_analysis,
        'tactical': tactical,
        'recommendations': recommendations,
        'evaluation': evaluation,
        'opening': opening,
    }


def analyze_move(fen: str, user_move: str, player_level: str = "Intermediate", 
                 color: str = "White", num_moves: int = 3) -> Dict[str, Any]:
    """Analyze a user's move and provide feedback with better alternatives."""
    board = chess.Board(fen)
    strat_agent = StrategyRecommendationAgent()
    
    try:
        # Parse user move
        move = board.parse_san(user_move) if not user_move.startswith(('a', 'b', 'c', 'd', 'e', 'f', 'g', 'h')) or len(user_move) != 4 else chess.Move.from_uci(user_move)
        
        if move not in board.legal_moves:
            return {'feedback': f"'{user_move}' is not a legal move in this position."}
        
        # Get user move score
        board.push(move)
        user_score = simple_static_eval(board)
        user_board_fen = board.fen()
        board.pop()
        
        # Get best moves
        recommendations = strat_agent.suggest(fen, top_n=num_moves, level=player_level)
        best_score = recommendations[0]['score'] if recommendations else user_score
        
        # Determine move quality
        score_diff = best_score - user_score
        if score_diff <= 0.1:
            quality = "Excellent"
            feedback = f"Great move! This is one of the best options in this position."
        elif score_diff <= 0.3:
            quality = "Good"
            feedback = f"Good move! There might be slightly better options, but this is solid."
        elif score_diff <= 0.6:
            quality = "Inaccuracy"
            feedback = f"This move is okay but not optimal. Consider the alternatives below."
        else:
            quality = "Mistake"
            feedback = f"This move loses advantage. The alternatives below are significantly better."
        
        return {
            'your_move_score': user_score,
            'best_move_score': best_score,
            'move_quality': quality,
            'feedback': feedback,
            'your_move_board': user_board_fen,
            'recommendations': recommendations
        }
        
    except Exception as e:
        return {'feedback': f"Could not parse move '{user_move}'. Try formats like 'e4', 'Nf3', 'O-O', or 'e2e4'."}
