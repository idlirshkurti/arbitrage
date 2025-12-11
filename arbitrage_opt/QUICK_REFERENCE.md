# Quick Reference Guide

## Project Structure

```
arbitrage_opt/
├── arbitrage_opt/          # Main package
│   ├── __init__.py        # Package exports
│   ├── client.py          # OddsAPIClient class
│   ├── config.py          # Configuration management
│   ├── utils.py           # Utility functions (arbitrage detection, odds conversion)
│   └── models/            # Data models
│       ├── __init__.py
│       └── odds.py        # Pydantic models for API responses
├── .env                   # Your API key (not committed to git)
├── .env.example          # Template for environment variables
├── .gitignore            # Git ignore patterns
├── .python-version       # Python version (3.14)
├── main.py               # Example usage script
├── pyproject.toml        # Project configuration
├── README.md             # Full documentation
└── uv.lock              # Dependency lock file
```

## Key Classes and Methods

### OddsAPIClient

Main client for interacting with The Odds API.

**Methods:**
- `get_sports()` - Get available sports
- `get_odds()` - Get odds with flexible filtering
- `get_event_odds()` - Get odds for specific event
- `get_scores()` - Get scores for recent/upcoming events
- `get_historical_odds()` - Get historical odds (paid plans)

### Models

**Sport** - Sports information
**Odds** - Event odds data
**Market** - Betting markets (h2h, spreads, totals)
**Bookmaker** - Bookmaker information
**OddsResponse** - Container for multiple odds

### Utility Functions

**Arbitrage Detection:**
- `find_arbitrage_opportunities()` - Find arbitrage bets
- `calculate_stake_distribution()` - Calculate optimal stakes

**Odds Conversion:**
- `format_odds_american_to_decimal()`
- `format_odds_decimal_to_american()`
- `calculate_implied_probability()`

**Analysis:**
- `get_bookmaker_comparison()` - Compare bookmakers

## Common Usage Patterns

### Basic Setup
```python
from arbitrage_opt import OddsAPIClient

client = OddsAPIClient()  # Reads from .env automatically
```

### Get All Data
```python
# Get all odds for a sport
odds = client.get_odds(sport='soccer_epl')
```

### Filtered Queries
```python
# Specific regions only
odds = client.get_odds(sport='basketball_nba', regions=['us'])

# Specific markets only
odds = client.get_odds(sport='soccer_epl', markets=['h2h'])

# Specific bookmakers only
odds = client.get_odds(sport='basketball_nba', bookmakers=['draftkings', 'fanduel'])

# Combine filters
odds = client.get_odds(
    sport='americanfootball_nfl',
    regions=['us'],
    markets=['spreads', 'totals'],
    bookmakers=['draftkings', 'fanduel', 'betmgm']
)
```

### Filter Results
```python
# Get all odds then filter
all_odds = client.get_odds(sport='soccer_epl')

# Filter by bookmaker
dk_only = all_odds.filter_by_bookmaker('draftkings')

# Filter by market
h2h_only = all_odds.filter_by_market('h2h')
```

### Find Arbitrage
```python
from arbitrage_opt import find_arbitrage_opportunities

odds = client.get_odds(sport='soccer_epl', markets=['h2h'])
opportunities = find_arbitrage_opportunities(odds, min_profit_percent=1.0)

for opp in opportunities:
    print(f"{opp['home_team']} vs {opp['away_team']}")
    print(f"Profit: {opp['profit_percent']:.2f}%")
```

## Environment Variables

Required:
- `ODDS_API_KEY` - Your API key from the-odds-api.com

Optional (with defaults):
- `DEFAULT_REGIONS=us,uk,eu`
- `DEFAULT_MARKETS=h2h,spreads,totals`
- `DEFAULT_ODDS_FORMAT=decimal`
- `REQUEST_TIMEOUT=30`

## Available Options

### Regions
- `us`, `uk`, `eu`, `au`

### Markets
- `h2h` - Moneyline/Match Winner
- `spreads` - Point Spreads
- `totals` - Over/Under
- `outrights` - Futures

### Odds Formats
- `decimal` - 2.50
- `american` - +150

## Running the Demo

```bash
# Make sure your API key is set in .env
uv run main.py
```

## Common Sport Keys

- `soccer_epl` - English Premier League
- `basketball_nba` - NBA
- `americanfootball_nfl` - NFL
- `icehockey_nhl` - NHL
- `baseball_mlb` - MLB
- `tennis_atp` - ATP Tennis

Run `client.get_sports()` to see all available sports.
