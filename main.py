import requests
import pandas as pd
import argparse
from rich.console import Console
from rich.table import Table
from datetime import datetime

console = Console()

LEAGUES = {
    "premier-league": ("soccer", "eng.1", "⚽ Premier League"),
    "la-liga":        ("soccer", "esp.1", "⚽ La Liga"),
    "nba":            ("basketball", "nba", "🏀 NBA"),
    "nfl":            ("football", "nfl", "🏈 NFL"),
    "nhl":            ("hockey", "nhl", "🏒 NHL"),
    "mlb":            ("baseball", "mlb", "⚾ MLB"),
}

def fetch_scores(sport, league):
    url = f"https://site.api.espn.com/apis/site/v2/sports/{sport}/{league}/scoreboard"
    response = requests.get(url)
    data = response.json()
    results = []

    for event in data.get("events", []):
        competition = event["competitions"][0]
        competitors = competition["competitors"]

        home = next(c for c in competitors if c["homeAway"] == "home")
        away = next(c for c in competitors if c["homeAway"] == "away")

        results.append({
            "Home": home["team"]["displayName"],
            "Away": away["team"]["displayName"],
            "Home Score": home.get("score", "-"),
            "Away Score": away.get("score", "-"),
            "Status": event["status"]["type"]["description"],
        })

    return results

def display_results(results, title):
    table = Table(title=title, style="cyan")
    table.add_column("Home Team", style="bold white")
    table.add_column("Score", justify="center", style="bold yellow")
    table.add_column("Away Team", style="bold white")
    table.add_column("Status", style="green")

    for r in results:
        score = f"{r['Home Score']} - {r['Away Score']}"
        table.add_row(r["Home"], score, r["Away"], r["Status"])

    console.print(table)

def save_to_csv(results, league_key):
    if not results:
        return
    df = pd.DataFrame(results)
    filename = f"{league_key}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    df.to_csv(filename, index=False)
    console.print(f"\n[green]💾 Saved to {filename}[/green]")

def main():
    parser = argparse.ArgumentParser(description="🏆 Sports Score Scraper")
    parser.add_argument(
        "--league",
        choices=LEAGUES.keys(),
        default="premier-league",
        help="League to fetch scores for"
    )
    parser.add_argument("--save", action="store_true", help="Save results to CSV")
    args = parser.parse_args()

    sport, league_id, title = LEAGUES[args.league]

    console.print(f"\n[bold cyan]🔍 Fetching {title} scores from ESPN...[/bold cyan]\n")

    results = fetch_scores(sport, league_id)

    if not results:
        console.print("[yellow]⚠️  No scores found right now. Try again later![/yellow]")
        return

    display_results(results, title)

    if args.save:
        save_to_csv(results, args.league)

if __name__ == "__main__":
    main()