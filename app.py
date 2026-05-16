from __future__ import annotations

import datetime as dt

import pandas as pd
import streamlit as st

from analysis import PropInput, analyze_pitcher_k
from data_sources import get_odds, get_today_games

st.set_page_config(page_title="MLB Prop Analyzer", page_icon="⚾", layout="wide")

st.title("⚾ MLB Prop Analyzer")
st.caption("Phone-friendly prop analysis for pitcher strikeouts, with more markets ready to add.")

with st.sidebar:
    st.header("Data")
    selected_date = st.date_input("Game date", value=dt.date.today())
    odds_key = st.text_input("TheOddsAPI key", type="password", help="Optional. Leave blank for manual prop entry.")
    st.caption("Tip: save this app to your phone home screen after hosting it.")

st.subheader("Today's MLB games")
try:
    games = get_today_games(selected_date.isoformat())
    if games.empty:
        st.info("No games found for this date.")
    else:
        st.dataframe(games, use_container_width=True, hide_index=True)
except Exception as exc:
    st.warning(f"Could not load MLB schedule: {exc}")

st.subheader("DraftKings prop board")
try:
    odds = get_odds(odds_key) if odds_key else pd.DataFrame()
    if odds.empty:
        st.info("No odds loaded. Enter your TheOddsAPI key or use manual entry below.")
    else:
        st.dataframe(odds, use_container_width=True, hide_index=True)
except Exception as exc:
    st.warning(f"Could not load odds: {exc}")

st.subheader("Analyze pitcher strikeout prop")
with st.form("k_prop_form"):
    c1, c2 = st.columns(2)
    with c1:
        pitcher = st.text_input("Pitcher", value="Jose Soriano")
        opponent = st.text_input("Opponent lineup/team", value="Los Angeles Dodgers")
        hand = st.selectbox("Pitcher hand", ["R", "L"])
        prop_line = st.number_input("K line", min_value=0.5, max_value=15.5, step=0.5, value=5.5)
        odds = st.number_input("American odds", step=1, value=-120)
    with c2:
        pitcher_k_rate = st.number_input("Pitcher season K%", min_value=0.0, max_value=50.0, value=23.0, step=0.1)
        pitcher_recent_k_rate = st.number_input("Pitcher recent K%", min_value=0.0, max_value=60.0, value=25.0, step=0.1)
        opponent_k_rate_vs_hand = st.number_input("Opponent projected lineup K% vs hand", min_value=0.0, max_value=40.0, value=22.5, step=0.1)
        similar_pitcher_avg_ks = st.number_input("Similar pitchers avg Ks vs this lineup/team", min_value=0.0, max_value=15.0, value=5.2, step=0.1)
        expected_ip = st.number_input("Expected innings", min_value=1.0, max_value=9.0, value=5.7, step=0.1)
    submitted = st.form_submit_button("Analyze prop")

if submitted:
    result = analyze_pitcher_k(PropInput(
        pitcher=pitcher,
        opponent=opponent,
        hand=hand,
        prop_line=prop_line,
        odds=int(odds),
        pitcher_k_rate=pitcher_k_rate,
        pitcher_recent_k_rate=pitcher_recent_k_rate,
        opponent_k_rate_vs_hand=opponent_k_rate_vs_hand,
        similar_pitcher_avg_ks=similar_pitcher_avg_ks,
        expected_ip=expected_ip,
    ))

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Projection", result["projection"])
    m2.metric("Over probability", f'{result["over_probability"]}%')
    m3.metric("Book implied", f'{result["implied_probability"]}%')
    m4.metric("Edge", f'{result["edge_pct"]}%')

    st.success(f'{result["grade"]} — model score {result["score"]}')
    st.write("### Notes")
    for note in result["notes"]:
        st.write(f"- {note}")

st.divider()
st.caption("This is a decision-support tool, not guaranteed betting advice. Confirm confirmed lineups, pitch count risk, weather, umpire, and odds movement before placing a wager.")
