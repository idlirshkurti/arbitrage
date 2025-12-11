"""Utility functions and helpers for working with odds data."""

from arbitrage_opt.models.odds import Market, Odds, OddsResponse


def find_arbitrage_opportunities(
    odds_response: OddsResponse,
    market_key: str = "h2h",
    min_profit_percent: float = 0.0,
) -> list[dict]:
    """Find potential arbitrage opportunities in odds data.

    Args:
        odds_response: OddsResponse containing odds data
        market_key: Market type to analyze (default: 'h2h')
        min_profit_percent: Minimum profit percentage to consider (default: 0.0)

    Returns:
        List of arbitrage opportunities with profit calculations

    Example:
        >>> odds = client.get_odds(sport='soccer_epl', markets=['h2h'])
        >>> opportunities = find_arbitrage_opportunities(odds, min_profit_percent=1.0)
        >>> for opp in opportunities:
        ...     print(f"Profit: {opp['profit_percent']:.2f}%")
    """
    opportunities = []

    for event in odds_response.odds:
        # Get all markets of the specified type
        markets = event.get_market(market_key)
        if not markets:
            continue

        # For h2h (2-way or 3-way markets)
        if market_key == "h2h":
            best_odds = _find_best_odds_per_outcome(markets)

            if len(best_odds) >= 2:
                # Calculate implied probabilities
                total_implied_prob = sum(1 / odds for odds in best_odds.values())

                # Arbitrage exists if total implied probability < 1
                if total_implied_prob < 1:
                    profit_percent = ((1 / total_implied_prob) - 1) * 100

                    if profit_percent >= min_profit_percent:
                        opportunities.append(
                            {
                                "event_id": event.id,
                                "sport": event.sport_title,
                                "home_team": event.home_team,
                                "away_team": event.away_team,
                                "commence_time": event.commence_time,
                                "market": market_key,
                                "best_odds": best_odds,
                                "total_implied_probability": total_implied_prob,
                                "profit_percent": profit_percent,
                            }
                        )

    return sorted(opportunities, key=lambda x: x["profit_percent"], reverse=True)


def _find_best_odds_per_outcome(markets: list[Market]) -> dict[str, float]:
    """Find the best odds for each outcome across all bookmakers.

    Args:
        markets: List of Market objects

    Returns:
        Dictionary mapping outcome names to best odds
    """
    best_odds: dict[str, float] = {}

    for market in markets:
        for outcome in market.outcomes:
            if outcome.name not in best_odds or outcome.price > best_odds[outcome.name]:
                best_odds[outcome.name] = outcome.price

    return best_odds


def calculate_stake_distribution(
    best_odds: dict[str, float], total_stake: float = 100.0
) -> dict[str, float]:
    """Calculate optimal stake distribution for arbitrage betting.

    Args:
        best_odds: Dictionary mapping outcome names to odds
        total_stake: Total amount to stake across all outcomes

    Returns:
        Dictionary mapping outcome names to stake amounts

    Example:
        >>> best_odds = {'Team A': 2.10, 'Team B': 2.05}
        >>> stakes = calculate_stake_distribution(best_odds, total_stake=100)
        >>> print(stakes)
        {'Team A': 48.19, 'Team B': 51.81}
    """
    total_implied_prob = sum(1 / odds for odds in best_odds.values())

    stakes = {}
    for outcome, odds in best_odds.items():
        # Stake proportional to implied probability
        implied_prob = 1 / odds
        stake = (implied_prob / total_implied_prob) * total_stake
        stakes[outcome] = round(stake, 2)

    return stakes


def get_bookmaker_comparison(event: Odds, market_key: str = "h2h") -> list[dict]:
    """Compare odds across all bookmakers for a specific event and market.

    Args:
        event: Odds object for a specific event
        market_key: Market type to compare

    Returns:
        List of dictionaries with bookmaker comparisons

    Example:
        >>> event = odds_response.odds[0]
        >>> comparison = get_bookmaker_comparison(event, market_key='h2h')
        >>> for bk in comparison:
        ...     print(f"{bk['bookmaker']}: {bk['odds']}")
    """
    comparison = []

    for bookmaker in event.bookmakers:
        for market in bookmaker.markets:
            if market.key == market_key:
                odds_dict = {outcome.name: outcome.price for outcome in market.outcomes}
                comparison.append(
                    {
                        "bookmaker": bookmaker.title,
                        "bookmaker_key": bookmaker.key,
                        "last_update": market.last_update,
                        "odds": odds_dict,
                    }
                )

    return comparison


def format_odds_american_to_decimal(american_odds: float) -> float:
    """Convert American odds to decimal format.

    Args:
        american_odds: American odds (e.g., +150, -200)

    Returns:
        Decimal odds

    Example:
        >>> format_odds_american_to_decimal(150)
        2.50
        >>> format_odds_american_to_decimal(-200)
        1.50
    """
    if american_odds > 0:
        return (american_odds / 100) + 1
    else:
        return (100 / abs(american_odds)) + 1


def format_odds_decimal_to_american(decimal_odds: float) -> int:
    """Convert decimal odds to American format.

    Args:
        decimal_odds: Decimal odds (e.g., 2.50)

    Returns:
        American odds

    Example:
        >>> format_odds_decimal_to_american(2.50)
        150
        >>> format_odds_decimal_to_american(1.50)
        -200
    """
    if decimal_odds >= 2.0:
        return int((decimal_odds - 1) * 100)
    else:
        return int(-100 / (decimal_odds - 1))


def calculate_implied_probability(odds: float, format: str = "decimal") -> float:
    """Calculate implied probability from odds.

    Args:
        odds: Odds value
        format: Odds format ('decimal' or 'american')

    Returns:
        Implied probability as a percentage

    Example:
        >>> calculate_implied_probability(2.0, 'decimal')
        50.0
        >>> calculate_implied_probability(100, 'american')
        50.0
    """
    if format == "american":
        odds = format_odds_american_to_decimal(odds)

    return (1 / odds) * 100
