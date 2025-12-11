"""Configuration module for loading environment variables."""

import os

from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Configuration class for Odds API settings."""

    def __init__(self) -> None:
        """Initialize configuration from environment variables."""
        self.api_key: str = os.getenv("ODDS_API_KEY", "")
        self.base_url: str = os.getenv("ODDS_API_BASE_URL", "https://api.the-odds-api.com/v4")
        self.default_regions: list[str] = self._parse_list(os.getenv("DEFAULT_REGIONS", "us,uk,eu"))
        self.default_markets: list[str] = self._parse_list(
            os.getenv("DEFAULT_MARKETS", "h2h,spreads,totals")
        )
        self.default_odds_format: str = os.getenv("DEFAULT_ODDS_FORMAT", "decimal")
        self.request_timeout: int = int(os.getenv("REQUEST_TIMEOUT", "30"))
        self.debug: bool = os.getenv("DEBUG", "false").lower() == "true"

    @staticmethod
    def _parse_list(value: str) -> list[str]:
        """Parse comma-separated string into list.

        Args:
            value: Comma-separated string

        Returns:
            List of stripped strings
        """
        return [item.strip() for item in value.split(",") if item.strip()]

    def validate(self) -> None:
        """Validate configuration.

        Raises:
            ValueError: If API key is not set
        """
        if not self.api_key:
            raise ValueError(
                "ODDS_API_KEY not found in environment variables. "
                "Please set it in your .env file or environment."
            )


# Global configuration instance
config = Config()
