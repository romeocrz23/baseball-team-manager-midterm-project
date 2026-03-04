"""
main.py

Command-line interface (CLI) for the Baseball Team Manager (OOP version).

This module provides the interactive menu and user input/validation helpers for
managing a baseball lineup using domain objects (`Player`, `Lineup`) defined in
`objects.py`, with persistence handled by the `db` module.

Features:
- Displays a header showing the current date, an optional game date, and days
  remaining until the game (if the game date is in the future).
- Menu-driven lineup operations:
  1) Display lineup
  2) Add player
  3) Remove player
  4) Move player
  5) Edit player position
  6) Edit player stats
  7) Exit

Key collaborators:
- `db.load_lineup()` / `db.save_lineup(lineup)` for loading/saving data
- `Player` and `Lineup` domain objects for business logic and data modeling
- `POSITIONS` constant (imported from `objects`) for position validation

Running this file directly starts the interactive program.
"""

from datetime import date

import db
from objects import Player, Lineup, POSITIONS

WIDTH = 64
"""Console width (in characters) used for centering and divider lines."""


def line(ch: str = "=", width: int = WIDTH) -> str:
    """
    Create a horizontal divider line.

    Args:
        ch: The character to repeat.
        width: Number of characters in the divider.

    Returns:
        A string consisting of `ch` repeated `width` times.
    """
    return ch * width


def format_positions() -> str:
    """
    Format the valid position codes for display.

    Returns:
        A comma-separated string of items in POSITIONS.
    """
    return ", ".join(POSITIONS)


def get_today_str() -> str:
    """
    Get today's date as an ISO string.

    Returns:
        Today's date formatted as YYYY-MM-DD.
    """
    return date.today().isoformat()


def get_game_date_str_or_blank() -> str:
    """
    Prompt the user for an optional game date.

    The user may:
    - Press Enter to leave the game date blank, or
    - Enter a date in ISO format (YYYY-MM-DD).

    Returns:
        The validated ISO date string, or "" if left blank.
    """
    while True:
        s = input("GAME DATE: ").strip()
        if s == "":
            return ""
        try:
            _ = date.fromisoformat(s)
            return s
        except ValueError:
            print("Invalid date. Please use YYYY-MM-DD.")


def days_until_game(game_date_str: str) -> int | None:
    """
    Compute the number of days until the given game date.

    Args:
        game_date_str: Game date in ISO format (YYYY-MM-DD), or "".

    Returns:
        - An integer number of days remaining if the date is in the future
        - None if `game_date_str` is blank or the date is today/past
    """
    if not game_date_str:
        return None
    game = date.fromisoformat(game_date_str)
    today = date.today()
    days = (game - today).days
    return days if days > 0 else None


def show_screen(today_str: str, game_date_str: str, days_until: int | None) -> None:
    """
    Print the main screen header and menu options.

    Args:
        today_str: Current date string (YYYY-MM-DD).
        game_date_str: Game date string (YYYY-MM-DD) or "".
        days_until: Days remaining until game date, or None if not applicable.
    """
    print(line("=", WIDTH))
    print("Baseball Team Manager".center(WIDTH))
    print()
    label_w = 17

    print(f"{'CURRENT DATE:':<{label_w}}{today_str}")
    print(f"{'GAME DATE:':<{label_w}}{game_date_str}")
    if days_until is not None:
        print(f"{'DAYS UNTIL GAME:':<{label_w}}{days_until}")
    print()
    print("MENU OPTIONS")
    print("1 - Display lineup")
    print("2 - Add player")
    print("3 - Remove player")
    print("4 - Move player")
    print("5 - Edit player position")
    print("6 - Edit player stats")
    print("7 - Exit program")
    print()
    print("POSITIONS")
    print(format_positions())
    print(line("=", WIDTH))


def get_menu_option(today_str: str, game_date_str: str, days_until: int | None) -> int:
    """
    Prompt for and validate a menu option selection.

    If the user enters invalid input, the main screen is re-printed.

    Args:
        today_str: Current date string used when re-printing the screen.
        game_date_str: Game date string used when re-printing the screen.
        days_until: Days until game used when re-printing the screen.

    Returns:
        An integer menu option in the range 1..7 (inclusive).
    """
    while True:
        s = input("\nMenu option: ").strip()
        try:
            n = int(s)
        except ValueError:
            print("Invalid menu option. Please try again.")
            show_screen(today_str, game_date_str, days_until)
            continue

        if 1 <= n <= 7:
            return n

        print("Invalid menu option. Please try again.")
        show_screen(today_str, game_date_str, days_until)


def get_required_string(prompt: str) -> str:
    """
    Prompt until the user enters a non-empty string.

    Args:
        prompt: Input prompt to show the user.

    Returns:
        A non-empty string with surrounding whitespace removed.
    """
    while True:
        s = input(prompt).strip()
        if s:
            return s
        print("This field is required. Please try again.")


def get_position() -> str:
    """
    Prompt until the user enters a valid position code.

    Returns:
        A position string from POSITIONS (uppercase).
    """
    while True:
        s = input("Position: ").strip().upper()
        if s in POSITIONS:
            return s
        print("Invalid position. Please try again.")


def get_int(prompt: str) -> int:
    """
    Prompt until the user enters a valid integer.

    Args:
        prompt: Input prompt to show the user.

    Returns:
        The integer value entered by the user.
    """
    while True:
        s = input(prompt).strip()
        try:
            return int(s)
        except ValueError:
            print("Invalid integer. Please try again.")


def get_stats() -> tuple[int, int]:
    """
    Prompt for and validate a player's batting stats.

    Validation rules:
    - At-bats and hits must be non-negative.
    - Hits must not exceed at-bats.

    Returns:
        A tuple of (ab, hits).
    """
    while True:
        ab = get_int("At bats: ")
        hits = get_int("Hits: ")
        if ab < 0 or hits < 0:
            print("Stats cannot be negative. Please try again.")
            continue
        if hits > ab:
            print("Hits cannot exceed at bats. Please try again.")
            continue
        return ab, hits


def get_lineup_number(prompt: str, lineup: Lineup) -> int:
    """
    Prompt for and validate a 1-based lineup number against a Lineup.

    Args:
        prompt: Input prompt to show the user.
        lineup: The Lineup instance used to validate range via `lineup.count`.

    Returns:
        A valid 1-based lineup index (1..lineup.count).
    """
    while True:
        n = get_int(prompt)
        if 1 <= n <= lineup.count:
            return n
        print("Invalid lineup number. Please try again.")


def display_lineup(lineup: Lineup) -> None:
    """
    Display the current lineup in a formatted table.

    Args:
        lineup: The Lineup instance to display. Iteration yields Player objects.
    """
    print(f"{'':3}{'Player':<24}{'POS':>5}{'AB':>8}{'H':>6}{'AVG':>7}")
    print(line("-", WIDTH))

    for i, p in enumerate(lineup, start=1):
        name = p.full_name
        print(f"{i:<2} {name:<24}{p.pos:>5}{p.ab:>8}{p.hits:>6}{p.avg:>7.3f}")

    print()


def add_player(lineup: Lineup) -> None:
    """
    Prompt for player details, create a Player, and add it to the lineup.

    Args:
        lineup: The Lineup instance to modify.
    """
    first = get_required_string("First name: ")
    last = get_required_string("Last name: ")
    pos = get_position()
    ab, hits = get_stats()

    player = Player(first=first, last=last, pos=pos, ab=ab, hits=hits)
    lineup.add(player)
    print(f"{player.full_name} was added.")


def remove_player(lineup: Lineup) -> None:
    """
    Remove a player from the lineup by 1-based lineup number.

    If the lineup is empty, this function returns immediately.

    Args:
        lineup: The Lineup instance to modify.
    """
    if lineup.count == 0:
        return
    n = get_lineup_number("Number: ", lineup)
    removed = lineup.remove(n)
    print(f"{removed.full_name} was deleted.")


def move_player(lineup: Lineup) -> None:
    """
    Move a player from one lineup position to another.

    This operation selects a current 1-based lineup number, then a new 1-based
    lineup number, and asks the Lineup to perform the move.

    Args:
        lineup: The Lineup instance to modify.
    """
    if lineup.count == 0:
        return
    current = get_lineup_number("Current lineup number: ", lineup)
    selected = lineup.get(current)
    print(f"{selected.full_name} was selected.")
    new = get_lineup_number("New lineup number: ", lineup)
    lineup.move(current, new)
    print(f"{selected.full_name} was moved.")


def edit_player_position(lineup: Lineup) -> None:
    """
    Edit a player's position by 1-based lineup number.

    Args:
        lineup: The Lineup instance to modify.
    """
    if lineup.count == 0:
        return
    n = get_lineup_number("Lineup number: ", lineup)
    player = lineup.get(n)
    print(f"You selected {player.full_name} POS={player.pos}")
    new_pos = get_position()
    lineup.edit_position(n, new_pos)
    print(f"{player.full_name} was updated.")


def edit_player_stats(lineup: Lineup) -> None:
    """
    Edit a player's batting stats by 1-based lineup number.

    Args:
        lineup: The Lineup instance to modify.
    """
    if lineup.count == 0:
        return
    n = get_lineup_number("Lineup number: ", lineup)
    player = lineup.get(n)
    print(f"You selected {player.full_name} AB={player.ab} H={player.hits}")
    ab, hits = get_stats()
    lineup.edit_stats(n, ab, hits)
    print(f"{player.full_name} was updated.")


def main() -> None:
    """
    Program entry point for the interactive CLI (Command-Line Interface).

    Loads the lineup from storage, gathers date information, prints the screen,
    then repeatedly processes user menu selections until the user exits.
    """
    lineup = db.load_lineup()

    today_str = get_today_str()
    game_date_str = get_game_date_str_or_blank()
    days_until = days_until_game(game_date_str)

    show_screen(today_str, game_date_str, days_until)

    while True:
        option = get_menu_option(today_str, game_date_str, days_until)

        if option == 1:
            display_lineup(lineup)
        elif option == 2:
            add_player(lineup)
            db.save_lineup(lineup)
        elif option == 3:
            remove_player(lineup)
            db.save_lineup(lineup)
        elif option == 4:
            move_player(lineup)
            db.save_lineup(lineup)
        elif option == 5:
            edit_player_position(lineup)
            db.save_lineup(lineup)
        elif option == 6:
            edit_player_stats(lineup)
            db.save_lineup(lineup)
        else:
            print("Bye!")
            break


if __name__ == "__main__":
    main()
    