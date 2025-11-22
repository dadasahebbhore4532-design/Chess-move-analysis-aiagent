import streamlit as st
import chess
import chess.engine

st.title("Simple Chess Move Analyzer")

# Input
fen = st.text_input("Chess Position (FEN)", value="rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1")
your_move = st.text_input("Your Move", placeholder="e.g., e4, Nf3, O-O")

if st.button("Analyze"):
    if fen and your_move:
        try:
            board = chess.Board(fen)
            
            # Parse move
            move = board.parse_san(your_move)
            
            if move in board.legal_moves:
                # Your move
                board.push(move)
                st.success(f"✅ Your move: {your_move}")
                
                # Simple evaluation (material count)
                def evaluate(b):
                    values = {chess.PAWN: 1, chess.KNIGHT: 3, chess.BISHOP: 3, 
                             chess.ROOK: 5, chess.QUEEN: 9, chess.KING: 0}
                    score = 0
                    for square, piece in b.piece_map().items():
                        value = values[piece.piece_type]
                        score += value if piece.color == chess.WHITE else -value
                    return score
                
                your_score = evaluate(board)
                board.pop()
                
                # Find best moves
                best_moves = []
                for legal_move in list(board.legal_moves)[:10]:  # Check top 10
                    board.push(legal_move)
                    score = evaluate(board)
                    best_moves.append((legal_move, score, board.san(legal_move)))
                    board.pop()
                
                # Sort by score (white wants higher, black wants lower)
                if board.turn == chess.WHITE:
                    best_moves.sort(key=lambda x: x[1], reverse=True)
                else:
                    best_moves.sort(key=lambda x: x[1])
                
                best_score = best_moves[0][1]
                
                # Compare
                st.write(f"Your move score: {your_score}")
                st.write(f"Best move score: {best_score}")
                
                if abs(your_score - best_score) <= 0.5:
                    st.success("🎉 Excellent move!")
                elif abs(your_score - best_score) <= 1:
                    st.info("👍 Good move!")
                else:
                    st.warning("⚠️ Not the best move")
                
                st.write("**Better alternatives:**")
                for i, (move, score, san) in enumerate(best_moves[:3]):
                    st.write(f"{i+1}. {san} (score: {score})")
                    
            else:
                st.error("❌ Illegal move!")
                
        except Exception as e:
            st.error(f"Error: {str(e)}")
    else:
        st.warning("Please enter both position and move")