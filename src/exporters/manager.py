import json
import csv
import os
import sqlite3
import logging
from abc import ABC, abstractmethod
from typing import List
import pandas as pd
from src.models.headline import Headline
from src.config.settings import settings

logger = logging.getLogger(__name__)

class BaseExporter(ABC):
    @abstractmethod
    def export(self, headlines: List[Headline], filename: str):
        pass

class JSONExporter(BaseExporter):
    def export(self, headlines: List[Headline], filename: str):
        path = os.path.join(settings.export.output_dir, f"{filename}.json")
        data = [h.model_dump() for h in headlines]
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, default=str)
        return path

class CSVExporter(BaseExporter):
    def export(self, headlines: List[Headline], filename: str):
        path = os.path.join(settings.export.output_dir, f"{filename}.csv")
        df = pd.DataFrame([h.model_dump() for h in headlines])
        df.to_csv(path, index=False)
        return path

class MarkdownExporter(BaseExporter):
    def export(self, headlines: List[Headline], filename: str):
        path = os.path.join(settings.export.output_dir, f"{filename}.md")
        with open(path, "w", encoding="utf-8") as f:
            f.write(f"# News Headlines - {filename}\n\n")
            f.write("| Title | Source | Sentiment | URL |\n")
            f.write("|-------|--------|-----------|-----|\n")
            for h in headlines:
                f.write(f"| {h.title} | {h.source} | {h.sentiment_label or 'N/A'} | [Link]({h.url}) |\n")
        return path

class SQLiteExporter(BaseExporter):
    def export(self, headlines: List[Headline], filename: str):
        path = os.path.join(settings.export.output_dir, "headlines.db")
        conn = sqlite3.connect(path)
        df = pd.DataFrame([h.model_dump() for h in headlines])
        # Convert HttpUrl to string for sqlite
        df['url'] = df['url'].astype(str)
        df.to_sql("headlines", conn, if_exists="append", index=False)
        conn.close()
        return path

class ExportManager:
    def __init__(self):
        self.exporters = {
            "json": JSONExporter(),
            "csv": CSVExporter(),
            "md": MarkdownExporter(),
            "sqlite": SQLiteExporter()
        }
        os.makedirs(settings.export.output_dir, exist_ok=True)

    def export_all(self, headlines: List[Headline]):
        timestamp = pd.Timestamp.now().strftime("%Y%m%d_%H%M%S")
        filename = f"headlines_{timestamp}"
        
        exported_paths = []
        for fmt in settings.export.formats:
            if fmt in self.exporters:
                path = self.exporters[fmt].export(headlines, filename)
                exported_paths.append(path)
                logger.info(f"Exported to {fmt}: {path}")
        
        if settings.export.compress:
            self._compress_exports(exported_paths, filename)
            
        return exported_paths

    def _compress_exports(self, paths: List[str], filename: str):
        import zipfile
        zip_path = os.path.join(settings.export.output_dir, f"{filename}.zip")
        with zipfile.ZipFile(zip_path, 'w') as zipf:
            for file in paths:
                if not file.endswith(".db"): # Don't zip the DB usually
                    zipf.write(file, os.path.basename(file))
        logger.info(f"Compressed exports to: {zip_path}")
