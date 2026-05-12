import asyncio
import argparse
import sys
import logging
from src.config.settings import settings
from src.services.scraper import AsyncScraper
from src.services.ai_service import AIService
from src.services.ui_service import UIService, console
from src.exporters.manager import ExportManager

# Configure logging
logging.basicConfig(
    level=settings.app.log_level,
    format="%(message)s",
    datefmt="[%X]",
    handlers=[UIService.get_rich_handler() if hasattr(UIService, 'get_rich_handler') else logging.StreamHandler()]
)

async def run_pipeline(args: argparse.Namespace):
    """
    Main orchestrator for the scraping pipeline.
    """
    UIService.print_banner()
    
    # 1. Initialize Services
    scraper = AsyncScraper(settings.sources)
    export_manager = ExportManager()
    
    # 2. Scrape Headlines
    with UIService.get_progress_bar() as progress:
        task = progress.add_task("[cyan]Scraping news sources...", total=None)
        headlines = await scraper.fetch_all()
        progress.update(task, completed=100, description="[green]Scraping complete!")

    if not headlines:
        console.print("[bold red]No headlines found. Check your configuration or network connection.[/bold red]")
        return

    # 3. AI Analysis
    with console.status("[bold blue]Analyzing sentiment & trends..."):
        headlines = AIService.analyze_sentiment(headlines)
        trends = AIService.detect_trends(headlines)

    # 4. Filter by keyword if provided
    if args.keyword:
        headlines = [h for h in headlines if args.keyword.lower() in h.title.lower()]
        console.print(f"[dim]Filtered by keyword '{args.keyword}': {len(headlines)} remains.[/dim]")

    # 5. Display Results
    UIService.display_headlines(headlines)
    UIService.display_summary(headlines, trends)

    # 6. Export
    with console.status("[bold magenta]Exporting results..."):
        export_manager.export_all(headlines)
    
    console.print("\n[bold green]✔ All tasks completed successfully![/bold green]")

def main():
    parser = argparse.ArgumentParser(description="Headline Harvester Pro")
    parser.add_argument("--keyword", "-k", help="Filter headlines by keyword")
    args = parser.parse_args()

    try:
        asyncio.run(run_pipeline(args))
    except KeyboardInterrupt:
        console.print("\n[bold yellow]Exiting...[/bold yellow]")
    except Exception as e:
        console.print(f"\n[bold red]Fatal Error: {e}[/bold red]")
        logging.exception(e)
        sys.exit(1)

if __name__ == "__main__":
    main()
