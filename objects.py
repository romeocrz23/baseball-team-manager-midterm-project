"""
objects.py

Domain (business) objects for the Baseball Team Manager program.

This module defines:
- `POSITIONS`: the set of valid baseball position codes accepted by the program.
- `Player`: a dataclass representing a single baseball player and their stats.
- `Lineup`: a collection class that manages an ordered list of Player objects
  using 1-based lineup numbering (as shown to users in the CLI).

Design notes:
- Validation rules live in `Player.set_position()` and `Player.set_stats()`.
- `Lineup` provides convenience methods for typical lineup operations:
  add, get, remove, move, and edit helpers for position/stats.
"""

from dataclasses import dataclass

POSITIONS = ("C", "1B", "2B", "3B", "SS", "LF", "CF", "RF", "P")
"""Tuple of valid baseball position codes used for input validation."""


@dataclass
class Player:
    """
    Represent a baseball player and their basic batting statistics.

    Attributes:
        first: Player's first name.
        last: Player's last name.
        pos: Position code (must be in POSITIONS).
        ab: At-bats (must be >= 0).
        hits: Hits (must be >= 0 and <= ab).
    """

    first: str
    last: str
    pos: str
    ab: int
    hits: int

    @property
    def full_name(self) -> str:
        """
        Return the player's full name.

        Returns:
            A single string "<first> <last>" with extra whitespace trimmed.
        """
        return f"{self.first} {self.last}".strip()

    @property
    def avg(self) -> float:
        """
        Compute the player's batting average (AVG).

        Returns:
            The batting average as a float. If `ab` is 0, returns 0.0.
        """
        if self.ab == 0:
            return 0.0
        return self.hits / self.ab

    def set_position(self, pos: str) -> None:
        """
        Update the player's position with validation.

        Args:
            pos: New position code.

        Raises:
            ValueError: If `pos` is not a valid position code.
        """
        if pos not in POSITIONS:
            raise ValueError("Invalid position.")
        self.pos = pos

    def set_stats(self, ab: int, hits: int) -> None:
        """
        Update the player's batting stats with validation.

        Args:
            ab: New at-bats value (must be >= 0).
            hits: New hits value (must be >= 0 and <= ab).

        Raises:
            ValueError: If stats are negative or if hits exceeds at-bats.
        """
        if ab < 0 or hits < 0:
            raise ValueError("Stats cannot be negative.")
        if hits > ab:
            raise ValueError("Hits cannot exceed at bats.")
        self.ab = ab
        self.hits = hits


class Lineup:
    """
    Manage an ordered list of Player objects using 1-based lineup numbering.

    The CLI displays lineup positions starting at 1. Internally, this class
    stores players in a standard 0-based Python list and converts between the
    two numbering schemes when needed.
    """

    def __init__(self, players: list[Player] | None = None) -> None:
        """
        Create a new Lineup.

        Args:
            players: Optional initial list of Player objects. If provided, a
                shallow copy is stored to avoid modifying the caller's list.
        """
        self._players: list[Player] = players[:] if players else []

    def __iter__(self):
        """
        Iterate over Player objects in lineup order.

        Returns:
            An iterator over the internal players list.
        """
        return iter(self._players)

    @property
    def count(self) -> int:
        """
        Return the number of players in the lineup.

        Returns:
            The number of Player objects currently stored.
        """
        return len(self._players)

    def add(self, player: Player) -> None:
        """
        Add a Player to the end of the lineup.

        Args:
            player: The Player to add.
        """
        self._players.append(player)

    def _index0(self, lineup_number: int) -> int:
        """
        Convert a 1-based lineup number to a 0-based list index.

        Args:
            lineup_number: 1-based lineup position (as shown to the user).

        Returns:
            The corresponding 0-based index.

        Raises:
            IndexError: If `lineup_number` is outside the valid range.
        """
        if lineup_number < 1 or lineup_number > self.count:
            raise IndexError("Lineup number out of range.")
        return lineup_number - 1

    def get(self, lineup_number: int) -> Player:
        """
        Retrieve a Player by 1-based lineup number.

        Args:
            lineup_number: 1-based lineup position.

        Returns:
            The Player at that lineup position.
        """
        return self._players[self._index0(lineup_number)]

    def remove(self, lineup_number: int) -> Player:
        """
        Remove and return a Player by 1-based lineup number.

        Args:
            lineup_number: 1-based lineup position.

        Returns:
            The removed Player.
        """
        return self._players.pop(self._index0(lineup_number))

    def move(self, from_number: int, to_number: int) -> None:
        """
        Move a player from one lineup position to another.

        Args:
            from_number: Current 1-based lineup position.
            to_number: New 1-based lineup position.
        """
        from_i = self._index0(from_number)
        to_i = self._index0(to_number)
        player = self._players.pop(from_i)
        self._players.insert(to_i, player)

    def edit_position(self, lineup_number: int, new_pos: str) -> None:
        """
        Update the position of the Player at the given lineup number.

        Args:
            lineup_number: 1-based lineup position.
            new_pos: New position code.
        """
        self.get(lineup_number).set_position(new_pos)

    def edit_stats(self, lineup_number: int, ab: int, hits: int) -> None:
        """
        Update the batting stats of the Player at the given lineup number.

        Args:
            lineup_number: 1-based lineup position.
            ab: New at-bats value.
            hits: New hits value.
        """
        self.get(lineup_number).set_stats(ab, hits)
        