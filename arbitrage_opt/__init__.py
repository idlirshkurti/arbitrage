"""Arbitrage Opt - A package for interacting with the Odds API."""

from arbitrage_opt.client import OddsAPIClient
from arbitrage_opt.models import Bookmaker, Market, Odds, OddsResponse, Sport
from arbitrage_opt.utils import (
    calculate_implied_probability,
    calculate_stake_distribution,
    find_arbitrage_opportunities,
    format_odds_american_to_decimal,
    format_odds_decimal_to_american,
    get_bookmaker_comparison,
)

__version__ = "0.1.0"
__all__ = [
    "OddsAPIClient",
    "Sport",
    "Odds",
    "Market",
    "Bookmaker",
    "OddsResponse",
    "find_arbitrage_opportunities",
    "calculate_stake_distribution",
    "get_bookmaker_comparison",
    "format_odds_american_to_decimal",
    "format_odds_decimal_to_american",
    "calculate_implied_probability",
]
