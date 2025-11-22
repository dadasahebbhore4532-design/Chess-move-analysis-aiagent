# Chess Strategy Advisor AI

This project is a Streamlit-based Chess Strategy Advisor with multi-agent analysis (heuristic agents now, optional Gemini LLM for richer explanations).

Features
- Paste a FEN or choose a sample position
- Visual chess board with highlights
- Position analysis (material, pawn structure, center control)
- Tactical detection (captures, checks, hanging pieces)
- Move recommendations (top N moves with explanations)
- Session-friendly UI and caching-ready helpers

Requirements
- Python 3.9+
- See `requirements.txt`

Setup
1. Create a virtual environment and activate it (PowerShell example):
```powershell
python -m venv .venv; .\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```
2. (Optional) Add Gemini API key to environment.
- Copy `.env.example` to `.env` and set `GEMINI_API_KEY`.

Run
```powershell
streamlit run app.py
```

Notes
- The implementation uses local heuristic agents (python-chess) to analyze positions. If you add a `GEMINI_API_KEY` in the environment, the code paths are prepared to include LLM-enhanced explanations.
- This is a functioning, documented starter project suitable for demonstration and further extension.

Future Enhancements
- Integrate Stockfish for deeper analysis
- Add CrewAI orchestration using remote agents
- Add opening book and master game database
- Add puzzle mode, training tracking, PDF export
