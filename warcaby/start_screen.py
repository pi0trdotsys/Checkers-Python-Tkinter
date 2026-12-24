"""Start screen: the pieces slide onto the board from under the title of the game."""

import time

MIDDLE = 300  # the board is 600 x 600
PLATE = "#2c2c2c"
GOLD = "#ffd700"
LIGHT = "#e6e6e6"

# Left brace of the NullPointer Studio mark in its 240 x 180 box (use with smooth=True).
STUDIO_BRACE = tuple(
    zip(
        (54, 32, 32, 32, 32, 32, 32, 10, 10, 32, 32, 32, 32, 32, 32, 54),
        (8, 8, 30, 30, 68, 68, 90, 90, 90, 90, 112, 112, 150, 150, 172, 172),
    )
)


def draw_studio(canvas, x, y, height, font_size, color, tags=()):
    """Draw the NullPointer Studio mark (an N in braces) and name with the middle at x, y."""
    name = canvas.create_text(
        x,
        y,
        text="NullPointer Studio",
        font=("Helvetica", font_size),
        fill=color,
        tags=tags,
    )
    k = height / 180
    canvas.move(name, 140 * k, 0)
    left = canvas.bbox(name)[0] - 280 * k
    top = y - height / 2
    for points, smooth in (
        (STUDIO_BRACE, True),
        ([(240 - u, v) for u, v in STUDIO_BRACE], True),
        ([(68, 153), (68, 33), (172, 153), (172, 33)], False),
    ):
        canvas.create_line(
            [(left + u * k, top + v * k) for u, v in points],
            smooth=smooth,
            fill=color,
            width=max(1, 14 * k),
            capstyle="round",
            joinstyle="round",
            tags=tags,
        )
    canvas.create_oval(
        left + 162 * k,
        top + 153 * k,
        left + 182 * k,
        top + 173 * k,
        fill=color,
        outline="",
        tags=tags,
    )


def phase(ms, start, end):
    """Progress from 0 to 1 between two moments, with a soft start and stop."""
    t = min(1.0, max(0.0, (ms - start) / (end - start)))
    return t * t * (3 - 2 * t)


def blend(a, b, t):
    """Color between a and b, because a canvas has no transparency."""
    parts = ((int(a[i : i + 2], 16), int(b[i : i + 2], 16)) for i in (1, 3, 5))
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in parts)


class StartScreen:
    """Sets up the pieces in 0.9 s. It only moves what is already drawn on the board, so the
    game does not wait for it: the first click redraws the board, which ends the animation.
    """

    DURATION = 900  # ms

    def __init__(self, canvas):
        self.canvas = canvas
        self.started = None
        self.pieces = [
            (item, canvas.coords(item)) for item in canvas.find_withtag("piece")
        ]
        self.plate = canvas.create_rectangle(
            0, 0, 0, 0, fill=PLATE, outline=GOLD, width=3, tags="title"
        )
        canvas.create_text(
            MIDDLE,
            282,
            text="TkCheckers",
            font=("Helvetica", 30, "bold italic"),
            fill=GOLD,
            tags=("title", "name"),
        )
        draw_studio(canvas, MIDDLE, 330, 21, 11, LIGHT, tags=("title", "studio"))
        self.kings = []
        for x, color in ((130, "white"), (470, "black")):
            for fill, outline, radius in ((GOLD, GOLD, 30), (color, "black", 27)):
                king = canvas.create_oval(
                    0, 0, 0, 0, fill=fill, outline=outline, tags="title"
                )
                self.kings.append((king, x, radius))
        self.draw(0)
        canvas.after(15, self.tick)

    def tick(self):
        if not self.canvas.find_withtag("title"):
            return
        # Planned before drawing, so an error in draw() cannot leave the title on the board.
        self.canvas.after(15, self.tick)
        if self.started is None:
            if not self.canvas.winfo_viewable():
                return
            self.started = time.perf_counter()
        ms = (time.perf_counter() - self.started) * 1000
        if ms >= self.DURATION:
            self.canvas.delete("title")
        self.draw(ms)

    def draw(self, ms):
        for item, (x1, y1, x2, y2) in self.pieces:
            x, y = (x1 + x2) / 2, (y1 + y2) / 2
            # The outer rows go first, so the pieces do not pass over each other.
            start = 330 - 1.1 * abs(y - MIDDLE) + 0.15 * abs(x - MIDDLE)
            left = 1 - phase(ms, start, start + 340)
            dx, dy = (MIDDLE - x) * left, (MIDDLE - y) * left
            self.canvas.coords(item, x1 + dx, y1 + dy, x2 + dx, y2 + dy)
        height = 65 * (1 - phase(ms, 780, 900))
        self.canvas.coords(self.plate, 75, MIDDLE - height, 525, MIDDLE + height)
        fade = phase(ms, 740, 810)
        for item, x, radius in self.kings:
            radius *= 1 - fade
            self.canvas.coords(
                item, x - radius, MIDDLE - radius, x + radius, MIDDLE + radius
            )
        state = "hidden" if fade == 1 else "normal"
        self.canvas.itemconfig("name", fill=blend(GOLD, PLATE, fade), state=state)
        self.canvas.itemconfig("studio", fill=blend(LIGHT, PLATE, fade), state=state)
