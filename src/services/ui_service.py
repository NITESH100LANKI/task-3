from typing import List
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn
from rich.logging import RichHandler
from rich.columns import Columns
from rich import print
from src.models.headline import Headline
from src.config.settings import settings

console = Console()

class UIService:
    @staticmethod
    def print_banner():
        banner = """
[bold cyan]
  _    _                _ _ _              _    _                               _            
 | |  | |              | | (_)            | |  | |                             | |           
 | |__| | ___  __ _  __| | |_ _ __   ___  | |__| | __ _ _ ____   _____  ___ _   _| |_ ___ _ __ 
 |  __  |/ _ \/ _` |/ _` | | | '_ \ / _ \ |  __  |/ _` | '__\ \ / / _ \/ __| __| | __/ _ \ '__|
 | |  | |  __/ (_| | (_| | | | | | |  __/ | |  | | (_| | |   \ V /  __/\__ \ |_| | |_  __/ |   
 |_|  |_|\___|\__,_|\__,_|_|_|_| |_|\___| |_|  |_|\__,_|_|    \_/ \___||___/\__|_|\__\___|_|   
[/bold cyan]
[dim]Automated News Headline Collector - v2.0.0[/dim]
"""
        console.print(Panel(banner, border_style="cyan"))

    @staticmethod
    def get_progress_bar():
        return Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(bar_width=None),
            TaskProgressColumn(),
            expand=True
        )

    @staticmethod
    def display_headlines(headlines: List[Headline]):
        table = Table(title="Fetched Headlines", expand=True, border_style="dim")
        table.add_column("Source", style="magenta", width=15)
        table.add_column("Headline", style="white")
        table.add_column("Sentiment", style="cyan", width=12)
        table.add_column("Time", style="green", width=12)

        for h in headlines[:20]: # Show top 20 in terminal
            sentiment_str = h.sentiment_label or "Neutral"
            color = "green" if sentiment_str == "Positive" else "red" if sentiment_str == "Negative" else "yellow"
            
            table.add_row(
                h.source,
                h.title,
                f"[{color}]{sentiment_str}[/{color}]",
                h.published_at.strftime("%H:%M") if h.published_at else "N/A"
            )
        
        console.print(table)
        if len(headlines) > 20:
            console.print(f"[dim]... and {len(headlines) - 20} more (see exports for full list)[/dim]")

    @staticmethod
    def display_summary(headlines: List[Headline], trends: List[tuple]):
        # Statistics Panel
        pos = len([h for h in headlines if h.sentiment_label == "Positive"])
        neg = len([h for h in headlines if h.sentiment_label == "Negative"])
        neu = len([h for h in headlines if h.sentiment_label == "Neutral"])

        stats_text = (
            f"Total Headlines: [bold]{len(headlines)}[/bold]\n"
            f"Positive: [green]{pos}[/green] | Neutral: [yellow]{neu}[/yellow] | Negative: [red]{neg}[/red]"
        )
        
        # Trends Panel
        trends_text = "\n".join([f"• {word}: [cyan]{count}[/cyan]" for word, count in trends])
        
        col1 = Panel(stats_text, title="Collection Summary", border_style="green")
        col2 = Panel(trends_text, title="Top Keywords", border_style="blue")
        
        console.print(Columns([col1, col2]))
