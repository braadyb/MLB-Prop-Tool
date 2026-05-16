# MLB Prop Analyzer - Phone Friendly Starter Tool

A mobile-friendly Streamlit app for quickly analyzing MLB betting props.

## What it does
- Pulls MLB games/probable pitchers from MLB Stats API.
- Pulls DraftKings odds from TheOddsAPI if you add an API key.
- Lets you manually enter a prop when odds are not available.
- Analyzes pitcher strikeout props using opponent K%, pitcher K rate, recent form, and line/odds implied probability.
- Provides a confidence grade, edge estimate, and quick notes.

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

Then open the local URL on your phone if your phone and computer are on the same Wi-Fi.

## Add your Odds API key
Create a `.env` file:
```bash
THE_ODDS_API_KEY=your_key_here
```

Or enter it in the app sidebar.

## Notes
- This starter focuses on pitcher strikeouts first because that is the prop you analyze most often.
- You can add more markets in `config.py` and `analysis.py`.
- Always confirm lineups and scratches before betting.
