from typing import Optional, Tuple

import chess
import chess.svg


def render_board_svg(fen: str, size: int = 400, highlight_move: Optional[Tuple[int, int]] = None) -> str:
    """Return an SVG string of the board for given FEN.

    This avoids requiring a native Cairo library at import time. If callers
    want PNG bytes, they may call `svg_to_png` which will attempt to use
    cairosvg if available.
    """
    board = chess.Board(fen)

    arrows = []
    if highlight_move:
        fr, to = highlight_move
        arrows = [(fr, to, '#00aa00')]

    svg = chess.svg.board(board=board, size=size, coordinates=True,
                          lastmove=board.peek() if board.move_stack else None,
                          arrows=arrows)
    return svg


def svg_to_png(svg: str) -> bytes:
    """Convert an SVG string to PNG bytes using cairosvg if available.

    Raises RuntimeError if cairosvg or its native cairo dependency is missing.
    """
    try:
        import cairosvg
    except Exception as e:
        raise RuntimeError("cairosvg or its native cairo dependency is not available") from e

    return cairosvg.svg2png(bytestring=svg.encode('utf-8'))

