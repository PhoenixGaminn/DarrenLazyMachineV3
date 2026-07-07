from pathlib import Path

import pandas as pd


class BaseRepository:
    """
    Base class for repositories that load configuration
    data from Excel files in the config folder.
    """

    def __init__(self, filename: str):

        self.root = Path(__file__).resolve().parents[2]

        self.file = self.root / "config" / filename

        self.df = None

        self.load()

    def load(self):

        self.df = pd.read_excel(
            self.file,
            dtype=str
        ).fillna("")

        # Remove accidental spaces from headers
        self.df.columns = self.df.columns.str.strip()

    def rows(self):
        return self.df.iterrows()

    def count(self):
        return len(self.df)
    
    def columns(self):

        return list(self.df.columns)