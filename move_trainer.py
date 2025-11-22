import streamlit as st
import chess
import random
import os
from groq import Groq
from chess_board import render_board_svg, svg_to_png
import streamlit.components.v1 as components

# Initialize Groq client
client = None
if os.getenv("GROQ_API_KEY"):
    client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# Random chess positions (White to move)
POSITIONS = [
    "rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1",
    "rnbqkb1r/pppp1ppp/5n2/4p3/2B1P3/8/PPPP1PPP/RNBQK1NR w KQkq - 2 3",
    "r1bqkbnr/pppp1ppp/2n5/4p3/4P3/5N2/PPPP1PPP/RNBQKB1R w KQkq - 2 3",
    "r1bqk2r/pppp1ppp/2n2n2/2b1p3/2B1P3/3P1N2/PPP2PPP/RNBQK2R w KQkq - 4 5",
    "r1bqkbnr/pppp1ppp/2n5/4p3/4P3/8/PPPP1PPP/RNBQKBNR w KQkq - 2 3",
    "r1bq1rk1/ppp2ppp/2n2n2/2b1p3/2B1P3/3P1N2/PPP2PPP/RNBQ1RK1 w - - 0 6",
    "r2qkb1r/ppp2ppp/2n2n2/3pp3/2PP4/2N2N2/PP2PPPP/R1BQKB1R w KQkq - 0 5",
    "rnbqk2r/pppp1ppp/5n2/2b1p3/2B1P3/5N2/PPPP1PPP/RNBQK2R w KQkq - 4 4"
]

def evaluate_position(board):
    """Simple material evaluation"""
    values = {chess.PAWN: 1, chess.KNIGHT: 3, chess.BISHOP: 3, 
             chess.ROOK: 5, chess.QUEEN: 9}
    score = 0
    for piece in board.piece_map().values():
        value = values.get(piece.piece_type, 0)
        score += value if piece.color == chess.WHITE else -value
    return score

def get_computer_move(board):
    """Computer plays as Black - simple best move selection"""
    best_moves = []
    for legal_move in board.legal_moves:
        board.push(legal_move)
        score = evaluate_position(board)
        best_moves.append((legal_move, score))
        board.pop()
    
    # Black wants lower scores
    best_moves.sort(key=lambda x: x[1])
    return best_moves[0][0] if best_moves else None

def simple_board_display(board):
    """Simple text-based chess board display"""
    piece_symbols = {
        chess.PAWN: {'white': '♙', 'black': '♟'},
        chess.ROOK: {'white': '♖', 'black': '♜'},
        chess.KNIGHT: {'white': '♘', 'black': '♞'},
        chess.BISHOP: {'white': '♗', 'black': '♝'},
        chess.QUEEN: {'white': '♕', 'black': '♛'},
        chess.KING: {'white': '♔', 'black': '♚'}
    }
    
    board_str = ""
    for rank in range(7, -1, -1):
        board_str += f"{rank + 1} "
        for file in range(8):
            square = chess.square(file, rank)
            piece = board.piece_at(square)
            if piece:
                color = 'white' if piece.color == chess.WHITE else 'black'
                symbol = piece_symbols[piece.piece_type][color]
            else:
                symbol = '·'
            board_str += symbol + " "
        board_str += "\n"
    board_str += "  a b c d e f g h"
    return board_str

def analyze_move_with_groq(board, user_move, best_move):
    """Analyze move using Groq LLM"""
    if not client:
        return "Groq API not available. Set GROQ_API_KEY environment variable."
    
    try:
        prompt = f"""
Analyze this chess move:
Position (FEN): {board.fen()}
Player's move: {user_move}
Best move: {best_move}

Provide a brief analysis (2-3 sentences) explaining:
1. Why the player's move is good/bad
2. What makes the best move better (if different)
3. Key tactical or positional considerations
"""
        
        response = client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model="llama-3.1-8b-instant",
            max_tokens=200
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Analysis error: {str(e)}"

st.title("Chess Move Trainer - You vs Computer")
st.write("🔥 You play White, Computer plays Black")

col1, col2 = st.columns([1, 1])
with col1:
    if st.button("🎲 Get Random Position"):
        st.session_state.position = random.choice(POSITIONS)
        st.session_state.move_history = []
        st.session_state.game_over = False
        st.rerun()

with col2:
    show_legal = st.toggle("Show Legal Moves", value=False)

if 'position' in st.session_state and not st.session_state.get('game_over', False):
    board = chess.Board(st.session_state.position)
    
    # Apply move history
    for move in st.session_state.get('move_history', []):
        board.push_uci(move)
    
    # Display chess board
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.write("**Current Position**")
        try:
            # Try PNG first
            svg = render_board_svg(board.fen(), size=400)
            png = svg_to_png(svg)
            st.image(png)
        except Exception:
            try:
                # Try SVG display
                svg = render_board_svg(board.fen(), size=400)
                components.html(svg, height=420)
            except Exception:
                # Fallback: simple text board
                st.code(simple_board_display(board), language=None)
    
    with col2:
        st.write(f"**Turn: {'White (You)' if board.turn == chess.WHITE else 'Black (Computer)'}**")
        
        # Show legal moves if toggled
        if show_legal and board.turn == chess.WHITE:
            legal_moves = [board.san(move) for move in board.legal_moves]
            st.write(f"**Legal moves ({len(legal_moves)}):**")
            # Group moves by piece type for better readability
            moves_text = ', '.join(legal_moves)
            if len(moves_text) > 100:
                st.text_area("Legal moves:", moves_text, height=100)
            else:
                st.write(moves_text)
    
        if board.turn == chess.WHITE:  # Player's turn
            # Use a unique key for each turn to reset input
            move_key = f"player_move_{len(st.session_state.get('move_history', []))}"
            your_move = st.text_input("Your Move (White)", placeholder="e.g., e4, Nf3, O-O", key=move_key)
        
            if st.button("Play Move"):
                if your_move:
                    try:
                        # Try to parse the move
                        move = board.parse_san(your_move.strip())
                        
                        if move in board.legal_moves:
                            # Evaluate player's move
                            board.push(move)
                            your_score = evaluate_position(board)
                            board.pop()
                            
                            # Find best moves
                            best_moves = []
                            for legal_move in board.legal_moves:
                                # Get SAN notation before pushing
                                san_move = board.san(legal_move)
                                board.push(legal_move)
                                score = evaluate_position(board)
                                best_moves.append((san_move, score, legal_move))
                                board.pop()
                            
                            best_moves.sort(key=lambda x: x[1], reverse=True)
                            best_move_san = best_moves[0][0]
                            best_score = best_moves[0][1]
                            
                            # Add move to history
                            st.session_state.move_history.append(move.uci())
                            
                            # Rate move
                            diff = best_score - your_score
                            if diff <= 0.5:
                                st.success("🎉 Excellent move!")
                            elif diff <= 1:
                                st.info("👍 Good move!")
                            else:
                                st.warning("⚠️ Not the best move")
                            
                            st.write(f"**Your move score:** {your_score:.1f}")
                            st.write(f"**Best move:** {best_move_san} (score: {best_score:.1f})")
                            
                            # Groq analysis
                            if client:
                                with st.spinner("Analyzing with AI..."):
                                    analysis = analyze_move_with_groq(board, your_move, best_move_san)
                                    st.write("**AI Analysis:**")
                                    st.write(analysis)
                            
                            # Apply player move
                            board.push(move)
                            
                            # Check if game over
                            if board.is_game_over():
                                st.session_state.game_over = True
                                result = board.result()
                                st.write(f"**Game Over! Result: {result}**")
                            else:
                                # Computer's turn
                                with st.spinner("Computer thinking..."):
                                    comp_move = get_computer_move(board)
                                    if comp_move:
                                        st.session_state.move_history.append(comp_move.uci())
                                        st.write(f"**Computer plays:** {board.san(comp_move)}")
                            
                            # Don't rerun to keep analysis visible
                            
                        else:
                            st.error("❌ Illegal move!")
                            
                    except ValueError as e:
                        # Show helpful error message for ambiguous moves
                        if "ambiguous" in str(e).lower():
                            # Find possible disambiguated moves
                            possible_moves = []
                            for legal_move in board.legal_moves:
                                san_move = board.san(legal_move)
                                if your_move.lower() in san_move.lower():
                                    possible_moves.append(san_move)
                            
                            if possible_moves:
                                st.error(f"❌ Ambiguous move! Try one of: {', '.join(possible_moves)}")
                            else:
                                st.error(f"❌ Invalid move: {your_move}")
                        else:
                            st.error(f"❌ Invalid move: {your_move}")
                    except Exception as e:
                        st.error(f"❌ Move error: {str(e)}")
        
        else:  # Computer's turn (shouldn't happen with auto-play)
            st.info("Computer is thinking...")

elif 'position' in st.session_state and st.session_state.get('game_over', False):
    board = chess.Board(st.session_state.position)
    for move in st.session_state.get('move_history', []):
        board.push_uci(move)
    
    st.write("**Game Over!**")
    
    # Show final position
    try:
        svg = render_board_svg(board.fen(), size=400)
        png = svg_to_png(svg)
        st.image(png)
    except Exception:
        try:
            svg = render_board_svg(board.fen(), size=400)
            components.html(svg, height=420)
        except Exception:
            st.code(simple_board_display(board), language=None)
    
    if st.button("Start New Game"):
        if 'position' in st.session_state:
            del st.session_state.position
        if 'move_history' in st.session_state:
            del st.session_state.move_history
        if 'game_over' in st.session_state:
            del st.session_state.game_over
        st.rerun()

else:
    st.info("🎯 Click 'Get Random Position' to start training!")
    
    if not os.getenv("GROQ_API_KEY"):
        st.warning("💡 Set GROQ_API_KEY environment variable for AI move analysis")