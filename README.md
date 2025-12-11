# Arbitrage Opt

A Python package for interacting with [The Odds API](https://the-odds-api.com/) to retrieve sports betting odds data.

## Features

- **Flexible Data Retrieval**: Get odds for any sport, region, market, or bookmaker
- **Optional Filtering**: All parameters are optional - specify what you need or get everything
- **Type-Safe Models**: Pydantic models for robust data validation
- **Easy Configuration**: Environment-based configuration with sensible defaults
- **Rich Filtering**: Filter results by bookmaker, market type, and more

## Installation

1. Install dependencies:
```bash
uv sync
```

2. Set up your API key:
```bash
# Copy the example env file
cp .env.example .env

# Edit .env and add your API key
# Get your API key from: https://the-odds-api.com/
```

## Quick Start

```python
from arbitrage_opt import OddsAPIClient

# Initialize client (reads from .env automatically)
client = OddsAPIClient()

# Get all available sports
sports = client.get_sports()

# Get odds for a specific sport (all regions, markets, and bookmakers)
odds = client.get_odds(sport='soccer_epl')

# Get odds with specific filters
odds = client.get_odds(
    sport='basketball_nba',
    regions=['us'],              # Optional: specific regions
    markets=['h2h', 'spreads'],  # Optional: specific markets
    bookmakers=['draftkings']    # Optional: specific bookmakers
)

# Filter results further
h2h_odds = odds.filter_by_market('h2h')
draftkings_odds = odds.filter_by_bookmaker('draftkings')
```

## Usage Examples

### Get Sports

```python
# Get all active sports
sports = client.get_sports(active_only=True)

# Get a specific sport
soccer = client.get_sports(sport_key='soccer_epl')
```

### Get Odds with Flexible Parameters

```python
# Get ALL odds for a sport (all regions, markets, bookmakers)
all_odds = client.get_odds(sport='soccer_epl')

# Get odds for specific regions
us_odds = client.get_odds(
    sport='basketball_nba',
    regions=['us']
)

# Get specific markets only
spreads = client.get_odds(
    sport='americanfootball_nfl',
    markets=['spreads', 'totals']
)

# Get specific bookmakers only
odds = client.get_odds(
    sport='soccer_epl',
    bookmakers=['draftkings', 'fanduel', 'betmgm']
)

# Combine filters
filtered_odds = client.get_odds(
    sport='basketball_nba',
    regions=['us', 'uk'],
    markets=['h2h'],
    bookmakers=['draftkings']
)
```

### Get Event-Specific Odds

```python
# Get odds for a specific event
event_odds = client.get_event_odds(
    sport='soccer_epl',
    event_id='event_id_here'
)
```

### Get Scores

```python
# Get recent and upcoming scores
scores = client.get_scores(
    sport='basketball_nba',
    days_from=3  # Include events from 3 days ago to now
)
```

### Filter Results

```python
# Get all odds then filter
all_odds = client.get_odds(sport='soccer_epl')

# Filter by specific bookmaker
draftkings_only = all_odds.filter_by_bookmaker('draftkings')

# Filter by market type
h2h_only = all_odds.filter_by_market('h2h')
spreads_only = all_odds.filter_by_market('spreads')
```

### Context Manager

```python
# Use as context manager for automatic cleanup
with OddsAPIClient() as client:
    odds = client.get_odds(sport='basketball_nba')
    # Process odds...
# Connection automatically closed
```

## Configuration

Edit `.env` file to configure defaults:

```bash
# Your API key (required)
ODDS_API_KEY=your_api_key_here

# Default regions (optional)
DEFAULT_REGIONS=us,uk,eu

# Default markets (optional)
DEFAULT_MARKETS=h2h,spreads,totals

# Default odds format (optional)
DEFAULT_ODDS_FORMAT=decimal

# Request timeout in seconds (optional)
REQUEST_TIMEOUT=30
```

## Available Parameters

### Regions
- `us` - United States
- `uk` - United Kingdom
- `eu` - Europe
- `au` - Australia

### Markets
- `h2h` - Head to Head (Moneyline)
- `spreads` - Point Spreads
- `totals` - Over/Under
- `outrights` - Futures/Outrights

### Odds Formats
- `decimal` - Decimal odds (e.g., 2.50)
- `american` - American odds (e.g., +150)

## Run the Demo

```bash
uv run main.py
```

## Development

### Code Quality Tools

This project uses `ruff` for linting and formatting, and `mypy` for type checking.

**Using just (if installed):**
```bash
# Run all checks
just check

# Run linter
just lint

# Auto-fix linting issues
just lint-fix

# Format code
just format

# Run type checker
just typecheck

# Run everything (format + lint + typecheck)
just all
```

**Using PowerShell (Windows):**
```powershell
# Run all checks
.\build.ps1 check

# Run linter
.\build.ps1 lint

# Auto-fix linting issues
.\build.ps1 lint-fix

# Format code
.\build.ps1 format

# Run type checker
.\build.ps1 typecheck

# Run everything
.\build.ps1 all

# See all available commands
.\build.ps1 help
```

**Manually:**
```bash
# Lint
uv run ruff check .

# Format
uv run ruff format .

# Type check
uv run mypy arbitrage_opt
```

## API Documentation

For more information about The Odds API, visit:
- [The Odds API Documentation](https://the-odds-api.com/liveapi/guides/v4/)
- [Get an API Key](https://the-odds-api.com/)

## License

MIT
