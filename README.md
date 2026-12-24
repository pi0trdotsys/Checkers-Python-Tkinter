<div align="center">

# TkCheckers

**Checkers for one player, against a computer that uses a small neural network to pick its moves.**

🇬🇧 English · [🇵🇱 Polski](README.pl.md)

[![CI](https://github.com/pi0trdotsys/Checkers-Python-Tkinter/actions/workflows/ci.yml/badge.svg)](https://github.com/pi0trdotsys/Checkers-Python-Tkinter/actions/workflows/ci.yml)
![Python 3.9–3.12](https://img.shields.io/badge/Python-3.9%E2%80%933.12-3776AB?logo=python&logoColor=white)
[![License](https://img.shields.io/github/license/pi0trdotsys/Checkers-Python-Tkinter)](LICENSE)

[Report a problem](https://github.com/pi0trdotsys/Checkers-Python-Tkinter/issues)

</div>

TkCheckers is the classic board game in a simple window made with Tkinter, the graphics library that comes with Python. You play white and the computer answers with black. The project shows on a small scale how to connect game rules, a graphical interface and a neural network, and the trained network is included.

## Screenshots

| Possible move | Capture | Next capture in the same turn | Piece in the last row |
|:---:|:---:|:---:|:---:|
| <img src="img/en/ch1.png" width="200" alt="Start of the game: the two fields where the chosen white piece can move are green"> | <img src="img/en/ch3.png" width="200" alt="Player's turn: the field behind a black piece is red, so the white piece can capture it"> | <img src="img/en/ch4.png" width="200" alt="Still the player's turn after a capture: another field is red, so the same piece can capture again"> | <img src="img/en/ch5.png" width="200" alt="A white piece in the last row has a gold ring"> |

## Features

- **You against the computer:** you play white and move first. The computer answers after two seconds.
- **Hints on the board:** click a piece and its possible moves turn green and captures turn red.
- **Several captures in one turn:** after a capture you can go on with the same piece, also backwards.
- **Neural network opponent:** the trained model is included (`trained_checkers_model.h5`), so there is no training before the game.
- **End of the game:** the window announces the winner when one side has no pieces left.
- **Polish and English:** the game follows your system language, and the switch in the bottom right corner changes it at once.

## Getting started

You need Python from 3.9 to 3.12, because the project uses TensorFlow 2.18, and Tkinter with Tk 8.6. On Ubuntu Tkinter is a separate package: `sudo apt install python3-tk`. On a Mac use Python from [python.org](https://www.python.org/downloads/), because the one from Apple has the older Tk 8.5.

### Install

```bash
git clone https://github.com/pi0trdotsys/Checkers-Python-Tkinter.git
cd Checkers-Python-Tkinter
python -m venv venv
source venv/bin/activate   # on Windows: venv\Scripts\activate
```

On Windows install the exact versions from the list:

```bash
pip install -r requirements.txt
```

This list contains a package that exists only for Windows (`tensorflow_intel`). On macOS and Linux install the two main libraries instead, and pip adds the rest:

```bash
pip install tensorflow==2.18.0 datasets==3.2.0
```

### Run

Start the game from the main folder of the project, because it looks for the model and the icon there:

```bash
python warcaby/app.py
```

The first start needs an internet connection and takes longer (see [Privacy](#privacy)).

## How to play

1. Click one of your white pieces. Green squares are its possible moves and red squares are captures.
2. Click a coloured square to move. If the same piece can capture again, it stays selected and you can go on.
3. Wait for the computer. The line above the board says whose turn it is.

Capturing is not compulsory for you, but the computer always captures when it can.

## How the computer picks a move

1. It checks its pieces one by one and takes the first capture it finds.
2. If there is none, the board is turned into 64 numbers and given to the network, which has two layers of 128 neurons and scores all 64 fields.
3. The first piece that can move goes to the best-scored field available to it. The computer does not repeat or take back its last move.

| File in `warcaby/` | What it does |
|---|---|
| `app.py` | window, clicks and the course of the game |
| `start_screen.py` | start animation and the studio logo |
| `i18n.py` | every text in English and Polish, and the saved language |
| `board.py` | board and rules for moves and captures |
| `ai.py` | neural network and the computer's moves |
| `data.py` | downloads the dataset of historical games |
| `piece.py` | description of a single piece |

## Privacy

The game sends nothing about you. On the first start it downloads a public dataset of historical games from Hugging Face, [`NikolaiZhdanov/historical-checkers-games`](https://huggingface.co/datasets/NikolaiZhdanov/historical-checkers-games), which takes about 11 MB on your disk. Later starts also work without the internet. The chosen language is saved on your computer, in a `TkCheckers/settings.json` file in your user folder.

## Tech stack

- Python and Tkinter
- TensorFlow with Keras (neural network) and NumPy
- Hugging Face `datasets`

## Development

```bash
pip install pytest numpy
python -m pytest -q
```

The tests check the rules on the board, the computer's helper functions and the start animation (this part only where there is a display). They do not need TensorFlow. GitHub Actions runs them on every pull request, together with a syntax check.

## Project status

Stable, with low activity. Known limitations:

- **Kings cannot move.** A piece that reaches the last row gets a gold ring, but then neither you nor the computer can move it. When the game checks who has won, it does not count kings either.
- When the computer has no legal move, its turn never ends and no winner is announced.
- The downloaded dataset is not used for training yet.
- You cannot undo a move, start again without closing the window or save the game.

## License

MIT, see [LICENSE](LICENSE).
