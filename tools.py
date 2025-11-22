import json
from typing import Tuple, List, Dict, Any

import chess

from config import PIECE_VALUES


def validate_fen(fen: str) -> Tuple[bool, str]:
    """Validate a FEN string and check basic legality."""
    try:
        board = chess.Board(fen)
    except Exception as e:
        return False, str(e)

    # basic legality: both kings exist
    pieces = board.piece_map()
    kings = [p for p in pieces.values() if p.symbol().upper() == 'K']
    if len(kings) != 2:
        return False, "Position must have two kings"

    return True, "OK"


def load_sample_positions(path: str = "sample_positions/famous_positions.json") -> List[Dict[str, Any]]:
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data.get("positions", [])
    except FileNotFoundError:
        return []


def material_balance(board: chess.Board) -> int:
    """Return material balance in centipawns (White minus Black)."""
    total = 0
    for sq, piece in board.piece_map().items():
        val = PIECE_VALUES.get(piece.symbol().upper(), 0)
        if piece.color == chess.WHITE:
            total += val
        else:
            total -= val
    return total


def format_eval(cp: int) -> str:
    """Format evaluation in centipawns to human-friendly string."""
    if cp is None:
        return "0 (equal)"
    # Convert to pawns
    pawns = cp / 100.0
    if abs(pawns) < 0.05:
        return "≈0"
    sign = "+" if pawns > 0 else ""
    return f"{sign}{pawns:.2f}"


def simple_static_eval(board: chess.Board) -> int:
    """A lightweight static evaluator combining material and mobility."""
    mat = material_balance(board)
    # mobility: number of legal moves white - black
    mobility = 0
    # quick: count legal moves for side to move and opponent
    w_moves = 0
    b_moves = 0
    for move in board.legal_moves:
        if board.turn == chess.WHITE:
            w_moves += 1
        else:
            b_moves += 1
    # after counting will be 0 because generator exhausted; alternative:
    # simpler mobility: count number of pieces
    w_pieces = sum(1 for p in board.piece_map().values() if p.color == chess.WHITE)
    b_pieces = sum(1 for p in board.piece_map().values() if p.color == chess.BLACK)
    mobility = (w_pieces - b_pieces) * 10
    return mat + mobility


def is_move_legal(fen: str, uci: str) -> bool:
    try:
        board = chess.Board(fen)
        move = chess.Move.from_uci(uci)
        return move in board.legal_moves
    except Exception:
        return False


def basic_opening_lookup(fen: str) -> str:
    # Very small opening DB; in real project, connect to an opening book
    fen_head = fen.split(' ')[0]
    small_db = {
        "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR": "Starting Position",
        # more could be added
    }
    return small_db.get(fen_head, "")
