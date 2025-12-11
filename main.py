"""Example usage of the Arbitrage Opt package."""

from arbitrage_opt import OddsAPIClient
from arbitrage_opt.config import config


def main():
    """Demonstrate usage of the Odds API client."""
    print("=== Arbitrage Opt - Odds API Client Demo ===\n")

    # Validate configuration
    try:
        config.validate()
    except ValueError as e:
        print(f"Configuration Error: {e}")
        print("\nPlease set your ODDS_API_KEY in the .env file.")
        print("Get your API key from: https://the-odds-api.com/")
        return

    # Initialize client (uses config from .env by default)
    with OddsAPIClient() as client:
        # Example 1: Get all available sports
        print("1. Fetching available sports...")
        sports = client.get_sports(active_only=True)
        print(f"   Found {len(sports)} active sports:")
        for sport in sports[:5]:  # Show first 5
            print(f"   - {sport.title} ({sport.key})")
        print()

        # Example 2: Get odds for a specific sport
        if sports:
            sport_key = sports[0].key
            print(f"2. Fetching odds for {sports[0].title}...")
            try:
                odds_response = client.get_odds(
                    sport=sport_key,
                    regions=["us", "uk"],
                    markets=["h2h"],  # Head-to-head market only
                )
                print(f"   Found {odds_response.total} events with odds")

                # Show first event details
                if odds_response.odds:
                    first_event = odds_response.odds[0]
                    print("\n   Sample Event:")
                    print(f"   - {first_event.home_team} vs {first_event.away_team}")
                    print(f"   - Commence: {first_event.commence_time}")
                    print(f"   - Bookmakers: {len(first_event.bookmakers)}")
                print()
            except Exception as e:
                print(f"   Error fetching odds: {e}\n")

        # Example 3: Get odds with specific bookmakers
        print("3. Fetching odds with specific bookmakers...")
        try:
            filtered_odds = client.get_odds(
                sport=sport_key,
                bookmakers=["draftkings", "fanduel"],  # Specific bookmakers
                markets=["h2h", "spreads"],
            )
            print(f"   Found {filtered_odds.total} events")

            # Filter results by market
            h2h_only = filtered_odds.filter_by_market("h2h")
            print(f"   Events with H2H markets: {h2h_only.total}")
        except Exception as e:
            print(f"   Error: {e}")

    print("\n=== Demo Complete ===")


if __name__ == "__main__":
    main()
