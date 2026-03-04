"""
db.py

CSV-based data (persistence) layer for the Baseball Team Manager (OOP version).

This module loads and saves lineup data using a `players.csv` file located in
the same directory as this script. It bridges the file format used for storage
with the domain objects used by the application (`Player` and `Lineup` from
`objects.py`).

CSV file format (one player per row, exactly four columns):
    full_name, pos, ab, hits

Where:
- full_name: Player's full name stored as a single string (e.g., "First Last").
- pos: Position code string (e.g., "SS", "CF").
- ab: At-bats as an integer (must be >= 0).
- hits: Hits as an integer (must be >= 0 and <= ab).

Behavior and validation:
- Malformed rows (not exactly 4 columns) are skipped.
- Rows with non-integer stats are skipped.
- Rows with invalid stat combinations (negative values, hits > ab) are skipped.
- If the file does not exist, `load_lineup()` returns an empty `Lineup`.

Helper functions:
- `_split_full_name()` converts the stored full-name string into first/last
  components for constructing `Player` objects.
"""

import csv
from pathlib import Path

from objects import Player, Lineup


DATA_FILE = Path(__file__).resolve().parent / "players.csv"
"""Path to the CSV file used to store lineup player data."""


def _split_full_name(full_name: str) -> tuple[str, str]:
    """
    Split a full name string into (first, last).

    The first token becomes the first name, and the remaining tokens (if any)
    are joined to form the last name. Extra whitespace is ignored.

    Args:
        full_name: A player name string, typically "First Last".

    Returns:
        A tuple (first, last). If `full_name` is blank/whitespace, returns ("", "").
    """
    parts = full_name.strip().split()
    if not parts:
        return "", ""
    first = parts[0]
    last = " ".join(parts[1:]).strip()
    return first, last


def load_lineup() -> Lineup:
    """
    Load and return a Lineup from the CSV file.

    Returns:
        A `Lineup` instance containing `Player` objects created from valid rows.

        If the file is missing, returns an empty Lineup.
        Malformed or invalid rows are ignored.
    """
    players: list[Player] = []
    try:
        with DATA_FILE.open("r", newline="", encoding="utf-8") as f:
            reader = csv.reader(f)
            for row in reader:
                if len(row) != 4:
                    continue

                full_name, pos, ab_s, hits_s = row
                first, last = _split_full_name(full_name)

                try:
                    ab = int(ab_s)
                    hits = int(hits_s)
                except ValueError:
                    continue

                if ab < 0 or hits < 0 or hits > ab:
                    continue

                players.append(Player(first=first, last=last, pos=pos, ab=ab, hits=hits))
    except FileNotFoundError:
        return Lineup([])

    return Lineup(players)


def save_lineup(lineup: Lineup) -> None:
    """
    Save the given Lineup to the CSV file, overwriting any existing contents.

    Args:
        lineup: A `Lineup` instance whose players will be written as CSV rows.
            Each row is written as:
                [full_name, pos, ab, hits]
    """
    with DATA_FILE.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        for p in lineup:
            writer.writerow([p.full_name, p.pos, p.ab, p.hits])
            