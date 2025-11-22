import os
import io
import json
from typing import Optional

import chess
import streamlit as st
import streamlit.components.v1 as components

from config import DEFAULTS
from tools import validate_fen, load_sample_positions, format_eval
from chess_board import render_board_svg, svg_to_png
from tasks import analyze_position, analyze_move


st.set_page_config(page_title="Chess Strategy Advisor", layout="wide")


def main():
    st.title("Chess Strategy Advisor AI ♟️")

    st.sidebar.title("Position & Settings")
    st.sidebar.markdown("A study assistant that analyzes chess positions.")

    # Load samples
    samples = load_sample_positions()
    sample_names = [p["name"] for p in samples]

    # Position input
    col1, col2 = st.columns([2, 1])

    with col1:
        fen = st.text_input("FEN notation", value=st.session_state.get('fen_input', DEFAULTS['starting_fen']), key='fen_input')
    with col2:
        sel = st.selectbox("Quick positions", options=["-- pick --"] + sample_names, key='sample_picker')
        if sel and sel != "-- pick --":
            for p in samples:
                if p["name"] == sel:
                    fen = p['fen']
                    break

    # Player settings
    st.subheader("Player Settings")
    player_level = st.selectbox("Player level", ["Beginner", "Intermediate", "Advanced", "Expert"], index=1)
    color = st.radio("Color playing", ["White", "Black"], index=0)
    game_phase = st.selectbox("Game phase", ["Not sure", "Opening", "Middlegame", "Endgame"], index=0)
    style = st.selectbox("Playing style preference", ["Balanced", "Aggressive", "Positional", "Defensive"], index=0)

    st.subheader("Analysis Options")
    depth = st.selectbox("Depth of analysis", ["Quick", "Standard", "Deep"], index=1)
    num_moves = st.selectbox("Number of moves to suggest", [3, 5, 7], index=1)
    show_tactics = st.checkbox("Show tactical variations", value=True)
    include_opening = st.checkbox("Include opening name", value=True)

    # Analysis mode selection
    analysis_mode = st.radio("Analysis Mode", ["Position Analysis", "Move Analysis"], index=0)
    
    if analysis_mode == "Move Analysis":
        st.subheader("Your Move")
        your_move = st.text_input("Enter your move (e.g., e2e4, Nf3, O-O)", key="your_move")
        analyze_btn = st.button("Analyze My Move")
    else:
        analyze_btn = st.button("Analyze Position")

    # Validate FEN
    is_valid, reason = validate_fen(fen)
    if not is_valid:
        st.error(f"Invalid FEN: {reason}")
        return

    # Show board
    st.subheader("Position")
    svg = render_board_svg(fen, size=480)
    # Try to convert to PNG for st.image if cairosvg available; otherwise embed SVG
    try:
        png = svg_to_png(svg)
        st.image(png)
    except Exception:
        # Fallback: embed raw SVG
        components.html(svg, height=520)

    if analyze_btn:
        if analysis_mode == "Move Analysis" and your_move:
            with st.spinner("Analyzing your move..."):
                result = analyze_move(fen=fen,
                                    user_move=your_move,
                                    player_level=player_level,
                                    color=color,
                                    num_moves=int(num_moves))
        else:
            with st.spinner("Analyzing position — agents working..."):
                result = analyze_position(fen=fen,
                                          player_level=player_level,
                                          color=color,
                                          game_phase=game_phase,
                                          style=style,
                                          depth=depth,
                                          num_moves=int(num_moves),
                                          show_tactics=show_tactics,
                                          include_opening=include_opening)

        if analysis_mode == "Move Analysis":
            # Move analysis results
            st.subheader("Move Analysis Results")
            
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Your Move Score", f"{result.get('your_move_score', 0):.2f}")
            with col2:
                st.metric("Best Move Score", f"{result.get('best_move_score', 0):.2f}")
            
            if result.get('move_quality'):
                if result['move_quality'] == 'Excellent':
                    st.success(f"✅ {result['move_quality']} move!")
                elif result['move_quality'] == 'Good':
                    st.info(f"👍 {result['move_quality']} move!")
                elif result['move_quality'] == 'Inaccuracy':
                    st.warning(f"⚠️ {result['move_quality']}")
                else:
                    st.error(f"❌ {result['move_quality']}")
            
            st.subheader("Feedback")
            st.write(result.get('feedback', 'No feedback available'))
            
            if result.get('your_move_board'):
                st.subheader("After Your Move")
                try:
                    svg_your = render_board_svg(result['your_move_board'], size=400)
                    png_your = svg_to_png(svg_your)
                    st.image(png_your)
                except Exception:
                    components.html(svg_your, height=420)
            
            st.subheader("Better Alternatives")
        else:
            # Display summary
            st.subheader("Summary")
            eval_text = format_eval(result.get('evaluation'))
            st.metric(label="Evaluation", value=eval_text)

            st.markdown("---")

            # Position analysis
            st.subheader("Position Analysis")
            st.write(result.get('position_analysis'))

            st.subheader("Tactical Opportunities")
            st.write(result.get('tactical'))

            st.subheader("Move Recommendations")
        recommendations = result.get('recommendations', [])
        if recommendations:
            for i, mv in enumerate(recommendations, 1):
                with st.expander(f"#{i}: {mv['san']} ({mv['uci']}) - Score: {mv['score']}"):
                    st.write(mv['explanation'])
                    col1, col2 = st.columns([1, 1])
                    with col1:
                        st.write(f"**From:** {chess.square_name(mv['from_sq'])}")
                        st.write(f"**To:** {chess.square_name(mv['to_sq'])}")
                    with col2:
                        try:
                            svg2 = render_board_svg(mv['fen_after'], size=300, highlight_move=(mv['from_sq'], mv['to_sq']))
                            png2 = svg_to_png(svg2)
                            st.image(png2)
                        except Exception:
                            components.html(svg2, height=320)
        else:
            st.write("No move recommendations available.")
            
        # Show move analysis warning if needed
        if analysis_mode == "Move Analysis" and analyze_btn and not your_move:
            st.warning("Please enter your move to analyze it.")


if __name__ == "__main__":
    main()
