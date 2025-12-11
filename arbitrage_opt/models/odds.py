"""Data models for Odds API responses using Pydantic."""

from datetime import datetime

from pydantic import BaseModel, Field


class Bookmaker(BaseModel):
    """Represents a bookmaker in the odds data."""

    key: str
    title: str
    last_update: datetime


class Outcome(BaseModel):
    """Represents an outcome within a market."""

    name: str
    price: float
    point: float | None = None


class Market(BaseModel):
    """Represents a betting market (e.g., h2h, spreads, totals)."""

    key: str
    last_update: datetime
    outcomes: list[Outcome]


class BookmakerWithMarkets(BaseModel):
    """Represents a bookmaker with their markets."""

    key: str
    title: str
    last_update: datetime
    markets: list[Market]


class Odds(BaseModel):
    """Represents odds data for a single event."""

    id: str
    sport_key: str
    sport_title: str
    commence_time: datetime
    home_team: str
    away_team: str
    bookmakers: list[BookmakerWithMarkets] = Field(default_factory=list)

    def get_bookmaker(self, bookmaker_key: str) -> BookmakerWithMarkets | None:
        """Get a specific bookmaker's data.

        Args:
            bookmaker_key: The key of the bookmaker to retrieve

        Returns:
            Bookmaker data if found, None otherwise
        """
        for bookmaker in self.bookmakers:
            if bookmaker.key == bookmaker_key:
                return bookmaker
        return None

    def get_market(self, market_key: str) -> list[Market]:
        """Get all markets of a specific type across all bookmakers.

        Args:
            market_key: The key of the market type (e.g., 'h2h', 'spreads')

        Returns:
            List of markets matching the key
        """
        markets = []
        for bookmaker in self.bookmakers:
            for market in bookmaker.markets:
                if market.key == market_key:
                    markets.append(market)
        return markets


class Sport(BaseModel):
    """Represents a sport available in the API."""

    key: str
    group: str
    title: str
    description: str
    active: bool
    has_outrights: bool


class OddsResponse(BaseModel):
    """Container for multiple odds objects."""

    odds: list[Odds]
    total: int = Field(default=0)

    def __init__(self, **data: list[Odds]) -> None:
        """Initialize OddsResponse.

        Args:
            **data: Keyword arguments including 'odds' list
        """
        if "odds" in data:
            data["total"] = len(data["odds"])
        super().__init__(**data)

    def filter_by_bookmaker(self, bookmaker_key: str) -> OddsResponse:
        """Filter odds to only include specific bookmaker.

        Args:
            bookmaker_key: The bookmaker key to filter by

        Returns:
            New OddsResponse with filtered data
        """
        filtered_odds = []
        for odd in self.odds:
            bookmaker = odd.get_bookmaker(bookmaker_key)
            if bookmaker:
                filtered_odd = odd.model_copy()
                filtered_odd.bookmakers = [bookmaker]
                filtered_odds.append(filtered_odd)
        return OddsResponse(odds=filtered_odds)

    def filter_by_market(self, market_key: str) -> OddsResponse:
        """Filter odds to only include specific market type.

        Args:
            market_key: The market key to filter by (e.g., 'h2h', 'spreads')

        Returns:
            New OddsResponse with filtered data
        """
        filtered_odds = []
        for odd in self.odds:
            filtered_bookmakers = []
            for bookmaker in odd.bookmakers:
                markets = [m for m in bookmaker.markets if m.key == market_key]
                if markets:
                    filtered_bookmaker = bookmaker.model_copy()
                    filtered_bookmaker.markets = markets
                    filtered_bookmakers.append(filtered_bookmaker)
            if filtered_bookmakers:
                filtered_odd = odd.model_copy()
                filtered_odd.bookmakers = filtered_bookmakers
                filtered_odds.append(filtered_odd)
        return OddsResponse(odds=filtered_odds)
