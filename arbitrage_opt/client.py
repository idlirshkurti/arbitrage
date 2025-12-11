"""Client for interacting with The Odds API."""

import logging

import requests
from requests.exceptions import RequestException, Timeout

from arbitrage_opt.config import config
from arbitrage_opt.models.odds import Odds, OddsResponse, Sport

logger = logging.getLogger(__name__)


class OddsAPIError(Exception):
    """Base exception for Odds API errors."""

    pass


class OddsAPIClient:
    """Client for interacting with The Odds API.

    This client provides methods to retrieve sports data, odds, and scores
    from The Odds API with flexible filtering options.
    """

    def __init__(
        self,
        api_key: str | None = None,
        base_url: str | None = None,
        timeout: int | None = None,
    ):
        """Initialize the Odds API client.

        Args:
            api_key: API key for authentication. Uses config default if not provided.
            base_url: Base URL for API. Uses config default if not provided.
            timeout: Request timeout in seconds. Uses config default if not provided.

        Raises:
            ValueError: If API key is not provided and not in config
        """
        self.api_key = api_key or config.api_key
        self.base_url = base_url or config.base_url
        self.timeout = timeout or config.request_timeout

        if not self.api_key:
            raise ValueError("API key is required. Set ODDS_API_KEY in .env or pass as parameter.")

        self.session = requests.Session()
        self.session.params = {"apiKey": self.api_key}

        if config.debug:
            logging.basicConfig(level=logging.DEBUG)

    def _make_request(
        self, endpoint: str, params: dict[str, str] | None = None
    ) -> dict[str, object] | list[dict[str, object]]:
        """Make a request to the API.

        Args:
            endpoint: API endpoint path
            params: Additional query parameters

        Returns:
            JSON response from the API

        Raises:
            OddsAPIError: If the request fails
        """
        url = f"{self.base_url}/{endpoint}"
        request_params = params or {}

        try:
            logger.debug(f"Making request to {url} with params: {request_params}")
            response = self.session.get(url, params=request_params, timeout=self.timeout)
            response.raise_for_status()

            # Log remaining requests
            remaining = response.headers.get("x-requests-remaining")
            used = response.headers.get("x-requests-used")
            if remaining:
                logger.info(f"API requests remaining: {remaining} (used: {used})")

            return response.json()

        except Timeout as e:
            raise OddsAPIError(f"Request to {url} timed out after {self.timeout}s") from e
        except RequestException as e:
            raise OddsAPIError(f"API request failed: {str(e)}") from e

    def get_sports(self, sport_key: str | None = None, active_only: bool = True) -> list[Sport]:
        """Retrieve available sports.

        Args:
            sport_key: Optional specific sport key to retrieve
            active_only: If True, only return currently active sports

        Returns:
            List of Sport objects

        Example:
            >>> client = OddsAPIClient()
            >>> sports = client.get_sports()
            >>> soccer = client.get_sports(sport_key="soccer_epl")
        """
        if sport_key:
            # If specific sport requested, get all sports and filter
            all_sports_response = self._make_request("sports")
            all_sports = (
                all_sports_response
                if isinstance(all_sports_response, list)
                else [all_sports_response]
            )
            sports_data = [
                s for s in all_sports if isinstance(s, dict) and s.get("key") == sport_key
            ]
        else:
            params = {"all": "false" if active_only else "true"}
            sports_response = self._make_request("sports", params)
            sports_data = (
                sports_response if isinstance(sports_response, list) else [sports_response]
            )

        return [Sport(**sport) for sport in sports_data]

    def get_odds(
        self,
        sport: str | None = None,
        regions: list[str] | None = None,
        markets: list[str] | None = None,
        bookmakers: list[str] | None = None,
        odds_format: str | None = None,
        date_format: str = "iso",
        event_ids: list[str] | None = None,
    ) -> OddsResponse:
        """Retrieve odds for sports events.

        Args:
            sport: Sport key (e.g., 'soccer_epl', 'basketball_nba').
                   If None, you must provide event_ids.
            regions: List of regions (e.g., ['us', 'uk', 'eu', 'au']).
                    Uses config default if not provided.
            markets: List of markets (e.g., ['h2h', 'spreads', 'totals']).
                    Uses config default if not provided.
            bookmakers: List of specific bookmaker keys to filter.
                       If None, returns all bookmakers.
            odds_format: Format for odds ('decimal' or 'american').
                        Uses config default if not provided.
            date_format: Format for dates ('iso' or 'unix').
            event_ids: List of specific event IDs to retrieve.

        Returns:
            OddsResponse object containing odds data

        Raises:
            ValueError: If neither sport nor event_ids is provided
            OddsAPIError: If the API request fails

        Example:
            >>> client = OddsAPIClient()
            >>> # Get all odds for English Premier League
            >>> odds = client.get_odds(sport='soccer_epl')
            >>> # Get specific markets
            >>> odds = client.get_odds(
            ...     sport='basketball_nba',
            ...     markets=['h2h', 'spreads'],
            ...     regions=['us']
            ... )
            >>> # Get specific bookmakers
            >>> odds = client.get_odds(
            ...     sport='soccer_epl',
            ...     bookmakers=['draftkings', 'fanduel']
            ... )
        """
        if not sport and not event_ids:
            raise ValueError("Either 'sport' or 'event_ids' must be provided")

        params = {
            "regions": ",".join(regions or config.default_regions),
            "markets": ",".join(markets or config.default_markets),
            "oddsFormat": odds_format or config.default_odds_format,
            "dateFormat": date_format,
        }

        if bookmakers:
            params["bookmakers"] = ",".join(bookmakers)

        if event_ids:
            params["eventIds"] = ",".join(event_ids)

        endpoint = f"sports/{sport}/odds" if sport else "odds"
        odds_data = self._make_request(endpoint, params)

        # Ensure we have a list
        if not isinstance(odds_data, list):
            odds_data = [odds_data]

        odds_objects = [Odds(**odd) for odd in odds_data]
        return OddsResponse(odds=odds_objects)

    def get_event_odds(
        self,
        sport: str,
        event_id: str,
        regions: list[str] | None = None,
        markets: list[str] | None = None,
        bookmakers: list[str] | None = None,
        odds_format: str | None = None,
        date_format: str = "iso",
    ) -> Odds:
        """Retrieve odds for a specific event.

        Args:
            sport: Sport key (e.g., 'soccer_epl', 'basketball_nba')
            event_id: Specific event ID
            regions: List of regions. Uses config default if not provided.
            markets: List of markets. Uses config default if not provided.
            bookmakers: List of specific bookmaker keys to filter.
            odds_format: Format for odds. Uses config default if not provided.
            date_format: Format for dates ('iso' or 'unix').

        Returns:
            Odds object for the specific event

        Raises:
            OddsAPIError: If the API request fails

        Example:
            >>> client = OddsAPIClient()
            >>> event_odds = client.get_event_odds(
            ...     sport='soccer_epl',
            ...     event_id='abc123xyz',
            ...     markets=['h2h']
            ... )
        """
        params = {
            "regions": ",".join(regions or config.default_regions),
            "markets": ",".join(markets or config.default_markets),
            "oddsFormat": odds_format or config.default_odds_format,
            "dateFormat": date_format,
        }

        if bookmakers:
            params["bookmakers"] = ",".join(bookmakers)

        endpoint = f"sports/{sport}/odds/{event_id}"
        odds_data = self._make_request(endpoint, params)
        if not isinstance(odds_data, dict):
            raise OddsAPIError("Expected dict response for event odds")

        return Odds(**odds_data)

    def get_scores(
        self,
        sport: str,
        days_from: int = 3,
        date_format: str = "iso",
    ) -> list[dict[str, object]]:
        """Retrieve scores for recent and upcoming events.

        Args:
            sport: Sport key (e.g., 'soccer_epl', 'basketball_nba')
            days_from: Number of days from now to include (1-3 for past, up to 1 for future)
            date_format: Format for dates ('iso' or 'unix')

        Returns:
            List of score dictionaries

        Example:
            >>> client = OddsAPIClient()
            >>> scores = client.get_scores(sport='basketball_nba', days_from=3)
        """
        params = {"daysFrom": str(days_from), "dateFormat": date_format}

        endpoint = f"sports/{sport}/scores"
        scores_data = self._make_request(endpoint, params)
        if isinstance(scores_data, list):
            return scores_data
        return [scores_data]

    def get_historical_odds(
        self,
        sport: str,
        date: str,
        regions: list[str] | None = None,
        markets: list[str] | None = None,
        bookmakers: list[str] | None = None,
        odds_format: str | None = None,
    ) -> OddsResponse:
        """Retrieve historical odds for a specific date.

        Note: This endpoint requires a paid API plan.

        Args:
            sport: Sport key
            date: ISO 8601 date string (e.g., '2024-01-15T12:00:00Z')
            regions: List of regions. Uses config default if not provided.
            markets: List of markets. Uses config default if not provided.
            bookmakers: List of specific bookmaker keys to filter.
            odds_format: Format for odds. Uses config default if not provided.

        Returns:
            OddsResponse object containing historical odds data

        Example:
            >>> client = OddsAPIClient()
            >>> historical = client.get_historical_odds(
            ...     sport='basketball_nba',
            ...     date='2024-01-15T12:00:00Z'
            ... )
        """
        params = {
            "date": date,
            "regions": ",".join(regions or config.default_regions),
            "markets": ",".join(markets or config.default_markets),
            "oddsFormat": odds_format or config.default_odds_format,
        }

        if bookmakers:
            params["bookmakers"] = ",".join(bookmakers)

        endpoint = f"historical/sports/{sport}/odds"
        odds_data = self._make_request(endpoint, params)

        if not isinstance(odds_data, list):
            odds_data = [odds_data]

        odds_objects = [Odds(**odd) for odd in odds_data]
        return OddsResponse(odds=odds_objects)

    def close(self) -> None:
        """Close the HTTP session."""
        self.session.close()

    def __enter__(self) -> OddsAPIClient:
        """Context manager entry."""
        return self

    def __exit__(self, exc_type: object, exc_val: object, exc_tb: object) -> None:
        """Context manager exit."""
        self.close()
