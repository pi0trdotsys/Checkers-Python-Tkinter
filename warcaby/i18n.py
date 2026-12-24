"""Every text of the game in English and Polish, and the saved choice between them."""

import ctypes
import json
import os
import re
import subprocess
import sys

LANGUAGES = ("en", "pl")
CHOICES = ("auto", "pl", "en")  # what the player can pick; "auto" follows the system

TEXTS = {
    "title": {"en": "Checkers", "pl": "Warcaby"},
    "start": {
        "en": "Click on a white piece to start the game!🚀",
        "pl": "Kliknij biały pionek, aby zacząć grę!🚀",
    },
    "player_turn": {"en": "Player's turn", "pl": "Kolej gracza"},
    "computer_turn": {"en": "Computer's turn", "pl": "Kolej komputera"},
    "white_wins": {"en": "Game Over! White wins!", "pl": "Koniec gry! Wygrywają białe!"},
    "black_wins": {
        "en": "Game Over! Black wins!",
        "pl": "Koniec gry! Wygrywają czarne!",
    },
}


def settings_path():
    if sys.platform == "win32":
        base = os.environ.get("APPDATA") or os.path.expanduser("~")
    elif sys.platform == "darwin":
        base = os.path.join(os.path.expanduser("~"), "Library", "Application Support")
    else:
        base = os.environ.get("XDG_CONFIG_HOME") or os.path.join(
            os.path.expanduser("~"), ".config"
        )
    return os.path.join(base, "TkCheckers", "settings.json")


def load_choice():
    """The saved choice, or "auto" when there is none or the file makes no sense."""
    try:
        with open(settings_path(), encoding="utf-8") as file:
            choice = json.load(file)["language"]
    except (OSError, ValueError, KeyError, TypeError):
        return "auto"
    return choice if choice in CHOICES else "auto"


def save_choice(choice):
    """Best effort: the game works also when the file cannot be written."""
    path = settings_path()
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as file:
            json.dump({"language": choice}, file)
    except OSError:
        pass


def _windows_language():
    # The low 10 bits are the language, 0x15 is Polish.
    language = ctypes.windll.kernel32.GetUserDefaultUILanguage()
    return "pl" if language & 0x3FF == 0x15 else "en"


def _mac_languages():
    """Languages from System Settings, the first one is in use."""
    result = subprocess.run(
        ["/usr/bin/defaults", "read", "-g", "AppleLanguages"],
        capture_output=True,
        text=True,
        timeout=5,
    )
    return re.findall(r"[A-Za-z]{2,3}(?:-\w+)*", result.stdout)


def _environment_languages():
    names = ("LC_ALL", "LC_MESSAGES", "LANG")
    locale = next((os.environ[name] for name in names if os.environ.get(name)), "")
    if locale.split(".")[0] in ("", "C", "POSIX"):
        return []
    return [*filter(None, os.environ.get("LANGUAGE", "").split(":")), locale]


def system_language():
    """"pl" when the system is in Polish, "en" for every other language."""
    try:
        if sys.platform == "win32":
            return _windows_language()
        languages = _mac_languages() if sys.platform == "darwin" else []
        languages = languages or _environment_languages()
    except (AttributeError, OSError, subprocess.SubprocessError):
        return "en"
    polish = languages and re.match(r"pl\b|pl_", languages[0], re.IGNORECASE)
    return "pl" if polish else "en"


_current = "en"


def set_language(choice):
    """Use "pl", "en" or, for "auto", the language of the system."""
    global _current
    _current = choice if choice in LANGUAGES else system_language()


def t(key):
    return TEXTS[key][_current]
