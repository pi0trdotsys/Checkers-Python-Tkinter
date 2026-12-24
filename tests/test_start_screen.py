"""Testy ekranu startowego (warcaby/start_screen.py). Bez ekranu są pomijane."""

import time
from types import SimpleNamespace

import pytest

tk = pytest.importorskip("tkinter")

import app
import i18n
import start_screen


@pytest.fixture
def game(monkeypatch, tmp_path):
    monkeypatch.setattr(app, "data_loader", lambda: [])  # bez pobierania partii z sieci
    monkeypatch.setattr(i18n, "settings_path", lambda: str(tmp_path / "gra" / "s.json"))
    monkeypatch.setattr(i18n, "system_language", lambda: "en")
    try:
        root = tk.Tk()
    except tk.TclError as error:
        pytest.skip(f"brak ekranu: {error}")
    root.geometry("675x675")
    yield app.CheckersApp(root)
    root.destroy()


def pieces(game):
    """Położenie kół, z których składają się pionki (dwa na pionek)."""
    canvas = game.canvas
    return [canvas.coords(item) for item in canvas.find_withtag("piece")]


def run(game, seconds, until=lambda: False):
    """Obsługuje okno przez podany czas albo do spełnienia warunku."""
    root = game.master
    end = time.monotonic() + seconds

    def check():
        if until() or time.monotonic() > end:
            root.quit()
        else:
            root.after(10, check)

    root.after(10, check)
    root.mainloop()


def title_is_gone(game):
    return not game.canvas.find_withtag("title")


def test_pieces_slide_from_the_middle_onto_their_squares(game):
    assert len(pieces(game)) == 48
    assert {(x1 + x2, y1 + y2) for x1, y1, x2, y2 in pieces(game)} == {(600, 600)}
    run(game, 10, until=lambda: title_is_gone(game))
    assert title_is_gone(game)
    after_animation = pieces(game)
    game.draw_board()
    game.draw_pieces()
    assert after_animation == pieces(game)


def test_first_click_ends_the_animation_and_selects_a_piece(game):
    run(game, 0.2)
    game.on_click(SimpleNamespace(x=37, y=7 * 75 + 37))
    assert game.selected_piece == (7, 0)
    assert title_is_gone(game)
    after_click = pieces(game)
    run(game, 0.2)
    assert title_is_gone(game)
    assert after_click == pieces(game)


def test_title_does_not_stay_after_a_drawing_error(game, monkeypatch):
    errors = []
    monkeypatch.setattr(start_screen.StartScreen, "draw", None)
    game.master.report_callback_exception = lambda *error: errors.append(error)
    run(game, 10, until=lambda: title_is_gone(game))
    assert title_is_gone(game)
    assert errors


def test_studio_mark_fits_below_the_board(game):
    run(game, 0.1)
    studio = game.master.winfo_children()[-1]
    assert studio.winfo_height() == studio.winfo_reqheight()
    assert game.canvas.winfo_height() == game.canvas.winfo_reqheight()
    assert studio.winfo_y() >= game.canvas.winfo_y() + game.canvas.winfo_height()


def test_language_switch_changes_the_texts_at_once_and_is_remembered(game):
    assert game.master.title() == "Checkers"
    assert "Click on a white piece" in game.game_label.cget("text")
    run(game, 0.1)
    switch = game.language_switch
    x, y = switch.coords("pl")
    switch.event_generate("<Motion>", x=x, y=y)  # Tk wybiera napis pod kursorem
    switch.event_generate("<Button-1>", x=x, y=y)
    assert game.master.title() == "Warcaby"
    assert "Kliknij biały pionek" in game.game_label.cget("text")
    game.update_game_label()
    assert game.game_label.cget("text") == "Kolej gracza"
    assert i18n.load_choice() == "pl"
    game.game_over("Black")
    game.choose_language("auto")  # system jest tu po angielsku
    assert game.game_label.cget("text") == "Game Over! Black wins!"


def test_language_switch_does_not_cover_the_studio_mark(game):
    switch = game.language_switch
    boxes = [switch.bbox(item) for item in switch.find_all()]
    boxes.sort()
    choices = [switch.bbox(choice) for choice in i18n.CHOICES]
    assert boxes[-3:] == choices
    for left, right in zip(boxes[-4:], choices):
        assert left[2] <= right[0]
    assert choices[-1][2] <= 600
