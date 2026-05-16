from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Dict, List

import numpy as np
import pandas as pd

from config import WEIGHTS
from data_sources import american_to_implied_prob


@dataclass
class PropInput:
    pitcher: str
    opponent: str
    hand: str
    prop_line: float
    odds: int
    pitcher_k_rate: float
    pitcher_recent_k_rate: float
    opponent_k_rate_vs_hand: float
    similar_pitcher_avg_ks: float
    expected_ip: float


def poisson_over_probability(mean: float, line: float) -> float:
    """Approximate P(Ks > line) using Poisson distribution."""
    threshold = math.floor(line)
    cumulative = 0.0
    for k in range(threshold + 1):
        cumulative += math.exp(-mean) * mean**k / math.factorial(k)
    return max(0.0, min(1.0, 1.0 - cumulative))


def analyze_pitcher_k(prop: PropInput) -> Dict[str, object]:
    # Convert K rates from percentages to decimals where needed.
    pitcher_k = prop.pitcher_k_rate / 100
    recent_k = prop.pitcher_recent_k_rate / 100
    opp_k = prop.opponent_k_rate_vs_hand / 100

    # Estimate batters faced. 4.25 BF/IP is a practical neutral baseline.
    expected_bf = prop.expected_ip * 4.25

    # Blend pitcher skill, recent form, and opponent matchup.
    blended_k_rate = (
        pitcher_k * WEIGHTS["pitcher_k_rate"] +
        recent_k * WEIGHTS["recent_pitcher_form"] +
        opp_k * WEIGHTS["opponent_k_rate"] +
        ((prop.similar_pitcher_avg_ks / max(expected_bf, 1)) * WEIGHTS["similar_hand_matchup"])
    ) / (
        WEIGHTS["pitcher_k_rate"] + WEIGHTS["recent_pitcher_form"] +
        WEIGHTS["opponent_k_rate"] + WEIGHTS["similar_hand_matchup"]
    )

    projection = blended_k_rate * expected_bf
    over_prob = poisson_over_probability(projection, prop.prop_line)
    implied = american_to_implied_prob(prop.odds)
    edge = over_prob - implied

    score = round((edge * 100) + ((projection - prop.prop_line) * 8), 1)
    if edge >= 0.06 and projection >= prop.prop_line + 0.6:
        grade = "Strong lean over"
    elif edge >= 0.025 and projection > prop.prop_line:
        grade = "Lean over"
    elif edge <= -0.04 or projection < prop.prop_line - 0.4:
        grade = "Pass / lean under"
    else:
        grade = "Thin edge / pass"

    notes: List[str] = []
    if prop.opponent_k_rate_vs_hand >= 24:
        notes.append("Opponent has an elevated K% versus this pitcher hand.")
    elif prop.opponent_k_rate_vs_hand <= 20:
        notes.append("Opponent profile is contact-heavy versus this pitcher hand.")

    if prop.pitcher_recent_k_rate > prop.pitcher_k_rate + 3:
        notes.append("Pitcher recent K form is above season baseline.")
    elif prop.pitcher_recent_k_rate < prop.pitcher_k_rate - 3:
        notes.append("Pitcher recent K form is below season baseline.")

    if prop.similar_pitcher_avg_ks > prop.prop_line:
        notes.append("Comparable pitchers have cleared or approached this line against similar matchup types.")
    else:
        notes.append("Comparable pitcher result is not clearly supportive of the over.")

    return {
        "pitcher": prop.pitcher,
        "opponent": prop.opponent,
        "line": prop.prop_line,
        "odds": prop.odds,
        "projection": round(projection, 2),
        "over_probability": round(over_prob * 100, 1),
        "implied_probability": round(implied * 100, 1),
        "edge_pct": round(edge * 100, 1),
        "score": score,
        "grade": grade,
        "notes": notes,
    }
