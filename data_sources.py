from __future__ import annotations

import datetime as dt
import os
from typing import Any, Dict, List, Optional

import pandas as pd
import requests
from dotenv import load_dotenv

from config import SPORT_KEY, REGIONS, BOOKMAKERS, DEFAULT_MARKETS

load_dotenv()

MLB_BASE = "https://statsapi.mlb.com/api/v1"
ODDS_BASE = "https://api.the-odds-api.com/v4"


def get_today_games(date: Optional[str] = None) -> pd.DataFrame:
    """Return today's MLB schedule with probable pitchers when available."""
    game_date = date or dt.date.today().isoformat()
    url = f"{MLB_BASE}/schedule"
    params = {
        "sportId": 1,
        "date": game_date,
        "hydrate": "probablePitcher,team,linescore",
    }
    res = requests.get(url, params=params, timeout=20)
    res.raise_for_status()
    payload = res.json()

    rows: List[Dict[str, Any]] = []
    for d in payload.get("dates", []):
        for game in d.get("games", []):
            away = game["teams"]["away"]
            home = game["teams"]["home"]
            rows.append({
                "gamePk": game.get("gamePk"),
                "gameDate": game.get("gameDate"),
                "away": away["team"]["name"],
                "home": home["team"]["name"],
                "away_probable": away.get("probablePitcher", {}).get("fullName", ""),
                "home_probable": home.get("probablePitcher", {}).get("fullName", ""),
                "status": game.get("status", {}).get("detailedState", ""),
            })
    return pd.DataFrame(rows)


def get_odds(api_key: Optional[str] = None, markets: str = DEFAULT_MARKETS) -> pd.DataFrame:
    """Pull prop odds from TheOddsAPI, filtered to DraftKings."""
    key = api_key or os.getenv("THE_ODDS_API_KEY")
    if not key:
        return pd.DataFrame()

    url = f"{ODDS_BASE}/sports/{SPORT_KEY}/odds"
    params = {
        "apiKey": key,
        "regions": REGIONS,
        "markets": markets,
        "bookmakers": BOOKMAKERS,
        "oddsFormat": "american",
    }
    res = requests.get(url, params=params, timeout=30)
    res.raise_for_status()
    games = res.json()

    rows: List[Dict[str, Any]] = []
    for game in games:
        for book in game.get("bookmakers", []):
            for market in book.get("markets", []):
                for outcome in market.get("outcomes", []):
                    rows.append({
                        "game": f"{game.get('away_team')} @ {game.get('home_team')}",
                        "commence_time": game.get("commence_time"),
                        "book": book.get("title"),
                        "market": market.get("key"),
                        "player": outcome.get("description", outcome.get("name", "")),
                        "side": outcome.get("name"),
                        "line": outcome.get("point"),
                        "price": outcome.get("price"),
                    })
    return pd.DataFrame(rows)


def american_to_implied_prob(odds: float) -> float:
    odds = float(odds)
    if odds < 0:
        return abs(odds) / (abs(odds) + 100)
    return 100 / (odds + 100)
