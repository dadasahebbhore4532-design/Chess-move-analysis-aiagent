import os

DEFAULTS = {
    "starting_fen": "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
}

# Piece values (centipawns)
PIECE_VALUES = {
    "P": 100,
    "N": 320,
    "B": 330,
    "R": 500,
    "Q": 900,
    "K": 20000,
}

# UI color scheme
UI = {
    "light_square": "#F0D9B5",
    "dark_square": "#B58863",
    "highlight_good": "#8BC34A",
    "highlight_bad": "#FF7043",
}

# Gemini API key (optional). If empty, app falls back to local heuristics.
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
