SPORT_KEY = "baseball_mlb"
REGIONS = "us"
BOOKMAKERS = "draftkings"
DEFAULT_MARKETS = "player_pitcher_strikeouts"

# Tunable model weights. Higher means more influence on confidence score.
WEIGHTS = {
    "pitcher_k_rate": 0.30,
    "opponent_k_rate": 0.25,
    "recent_pitcher_form": 0.20,
    "similar_hand_matchup": 0.15,
    "price_value": 0.10,
}
