"""Testy słownika i wyboru języka (warcaby/i18n.py)."""

import pathlib
import re

import pytest

import i18n

SOURCES = pathlib.Path(i18n.__file__).parent


@pytest.fixture(autouse=True)
def settings(monkeypatch, tmp_path):
    path = tmp_path / "gra" / "settings.json"
    monkeypatch.setattr(i18n, "settings_path", lambda: str(path))
    yield path
    i18n.set_language("en")


@pytest.mark.parametrize("key", i18n.TEXTS)
def test_text_is_complete_in_both_languages(key):
    assert set(i18n.TEXTS[key]) == set(i18n.LANGUAGES)
    assert all(text.strip() for text in i18n.TEXTS[key].values())
    fields = [re.findall(r"\{\w*\}", text) for text in i18n.TEXTS[key].values()]
    assert sorted(fields[0]) == sorted(fields[1])


def test_every_text_is_used_and_exists():
    code = (SOURCES / "app.py").read_text(encoding="utf-8")
    for key in re.findall(r"\bt\(\"(\w+)\"\)", code):
        assert key in i18n.TEXTS
    assert [key for key in i18n.TEXTS if f'"{key}"' not in code] == []


def test_no_polish_letters_in_texts_outside_the_dictionary():
    for file in SOURCES.glob("*.py"):
        if file.name != "i18n.py":
            code = re.sub(r"#.*", "", file.read_text(encoding="utf-8"))
            assert re.findall("[ąćęłńóśźżĄĆĘŁŃÓŚŹŻ]", code) == [], file.name


@pytest.mark.parametrize(
    "environment, expected",
    [
        ({"LANG": "pl_PL.UTF-8"}, "pl"),
        ({"LANG": "de_DE.UTF-8"}, "en"),
        ({"LANG": "pl_PL.UTF-8", "LC_ALL": "C.UTF-8"}, "en"),
        ({"LANG": "en_US.UTF-8", "LANGUAGE": "pl:en"}, "pl"),
        ({}, "en"),
    ],
)
def test_language_of_linux(monkeypatch, environment, expected):
    monkeypatch.setattr(i18n.sys, "platform", "linux")
    for name in ("LC_ALL", "LC_MESSAGES", "LANG", "LANGUAGE"):
        monkeypatch.delenv(name, raising=False)
    for name, value in environment.items():
        monkeypatch.setenv(name, value)
    assert i18n.system_language() == expected


@pytest.mark.parametrize("first, expected", [("pl-PL", "pl"), ("en-PL", "en")])
def test_language_of_macos(monkeypatch, first, expected):
    monkeypatch.setattr(i18n.sys, "platform", "darwin")
    monkeypatch.setattr(i18n, "_mac_languages", lambda: [first, "pl-PL"])
    assert i18n.system_language() == expected


def test_choice_is_saved_and_wins_over_the_system(monkeypatch):
    monkeypatch.setattr(i18n, "system_language", lambda: "pl")
    for choice, expected in (("auto", "Warcaby"), ("en", "Checkers"), ("pl", "Warcaby")):
        i18n.save_choice(choice)
        assert i18n.load_choice() == choice
        i18n.set_language(choice)
        assert i18n.t("title") == expected


@pytest.mark.parametrize("content", ["", "[]", "{}", '{"language": "de"}'])
def test_broken_settings_mean_the_system_language(settings, content):
    assert i18n.load_choice() == "auto"  # nie ma jeszcze pliku
    settings.parent.mkdir()
    settings.write_text(content)
    assert i18n.load_choice() == "auto"
