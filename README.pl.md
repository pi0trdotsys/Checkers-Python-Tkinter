<div align="center">

# TkCheckers

**Warcaby dla jednej osoby, przeciwko komputerowi, który wybiera ruchy z pomocą małej sieci neuronowej.**

[🇬🇧 English](README.md) · 🇵🇱 Polski

[![CI](https://github.com/pi0trdotsys/Checkers-Python-Tkinter/actions/workflows/ci.yml/badge.svg)](https://github.com/pi0trdotsys/Checkers-Python-Tkinter/actions/workflows/ci.yml)
![Python 3.9–3.12](https://img.shields.io/badge/Python-3.9%E2%80%933.12-3776AB?logo=python&logoColor=white)
[![License](https://img.shields.io/github/license/pi0trdotsys/Checkers-Python-Tkinter)](LICENSE)

[Zgłoś problem](https://github.com/pi0trdotsys/Checkers-Python-Tkinter/issues)

</div>

TkCheckers to klasyczna gra planszowa w prostym oknie zrobionym w Tkinterze, bibliotece graficznej dostarczanej z Pythonem. Grasz białymi, a komputer odpowiada czarnymi. Projekt pokazuje na małym przykładzie, jak połączyć reguły gry, interfejs graficzny i sieć neuronową, a wytrenowana sieć jest w zestawie.

## Zrzuty ekranu

| Możliwy ruch | Bicie | Kolejne bicie w tej samej turze | Pionek w ostatnim rzędzie |
|:---:|:---:|:---:|:---:|
| <img src="img/pl/ch1.png" width="200" alt="Początek gry: dwa pola, na które może iść wybrany biały pionek, są zielone"> | <img src="img/pl/ch3.png" width="200" alt="Kolej gracza: pole za czarnym pionkiem jest czerwone, więc biały może go zbić"> | <img src="img/pl/ch4.png" width="200" alt="Po biciu nadal kolej gracza: następne pole jest czerwone, więc ten sam pionek może bić dalej"> | <img src="img/pl/ch5.png" width="200" alt="Biały pionek w ostatnim rzędzie ma złotą obwódkę"> |

## Funkcje

- **Ty przeciwko komputerowi:** grasz białymi i zaczynasz. Komputer odpowiada po dwóch sekundach.
- **Podpowiedzi na planszy:** kliknij pionek, a możliwe ruchy zaświecą się na zielono, a bicia na czerwono.
- **Kilka bić w jednej turze:** po zbiciu możesz iść dalej tym samym pionkiem, także do tyłu.
- **Przeciwnik z siecią neuronową:** wytrenowany model jest w zestawie (`trained_checkers_model.h5`), więc przed grą nie ma treningu.
- **Koniec gry:** okno ogłasza zwycięzcę, gdy jedna strona nie ma już pionków.
- **Po polsku i po angielsku:** gra mówi w języku systemu, a przełącznik w prawym dolnym rogu zmienia go od razu.

## Jak zacząć

Potrzebujesz Pythona od 3.9 do 3.12, bo projekt używa TensorFlow 2.18, oraz Tkintera z Tk 8.6. W Ubuntu Tkinter to osobny pakiet: `sudo apt install python3-tk`. Na Macu użyj Pythona z [python.org](https://www.python.org/downloads/), bo ten od Apple ma starsze Tk 8.5.

### Instalacja

```bash
git clone https://github.com/pi0trdotsys/Checkers-Python-Tkinter.git
cd Checkers-Python-Tkinter
python -m venv venv
source venv/bin/activate   # w systemie Windows: venv\Scripts\activate
```

Na Windowsie zainstaluj dokładne wersje z listy:

```bash
pip install -r requirements.txt
```

Na tej liście jest pakiet, który istnieje tylko dla Windowsa (`tensorflow_intel`). Na macOS i Linuksie zainstaluj zamiast niej dwie główne biblioteki, a pip dobierze resztę:

```bash
pip install tensorflow==2.18.0 datasets==3.2.0
```

### Uruchomienie

Uruchamiaj grę z głównego folderu projektu, bo tam szuka modelu i ikony:

```bash
python warcaby/app.py
```

Pierwszy start wymaga internetu i trwa dłużej (zobacz [Prywatność](#prywatność)).

## Jak grać

1. Kliknij jeden ze swoich białych pionków. Zielone pola to możliwe ruchy, a czerwone to bicia.
2. Kliknij kolorowe pole, żeby wykonać ruch. Jeśli ten sam pionek może bić dalej, zostaje zaznaczony i możesz kontynuować.
3. Poczekaj na komputer. Napis nad planszą mówi, czyja jest kolej.

Ty nie musisz bić, ale komputer bije zawsze, gdy może.

## Jak komputer wybiera ruch

1. Sprawdza po kolei swoje pionki i wykonuje pierwsze bicie, które znajdzie.
2. Jeśli żadnego nie ma, plansza zamienia się w 64 liczby i trafia do sieci, która ma dwie warstwy po 128 neuronów i ocenia wszystkie 64 pola.
3. Pierwszy pionek, który może się ruszyć, idzie na najlepiej ocenione dostępne pole. Komputer nie powtarza ani nie cofa swojego ostatniego ruchu.

| Plik w `warcaby/` | Co robi |
|---|---|
| `app.py` | okno, kliknięcia i przebieg gry |
| `start_screen.py` | animacja startowa i logo studia |
| `i18n.py` | wszystkie teksty po polsku i angielsku oraz zapisany język |
| `board.py` | plansza oraz zasady ruchów i bić |
| `ai.py` | sieć neuronowa i ruchy komputera |
| `data.py` | pobiera zbiór historycznych partii |
| `piece.py` | opis pojedynczego pionka |

## Prywatność

Gra nie wysyła niczego o Tobie. Przy pierwszym uruchomieniu pobiera z Hugging Face publiczny zbiór historycznych partii [`NikolaiZhdanov/historical-checkers-games`](https://huggingface.co/datasets/NikolaiZhdanov/historical-checkers-games), który zajmuje na dysku ok. 11 MB. Kolejne uruchomienia działają też bez internetu. Wybrany język zapisuje się na Twoim komputerze, w pliku `TkCheckers/settings.json` w folderze użytkownika.

## Technologie

- Python i Tkinter
- TensorFlow z Keras (sieć neuronowa) oraz NumPy
- Hugging Face `datasets`

## Dla deweloperów

```bash
pip install pytest numpy
python -m pytest -q
```

Testy sprawdzają zasady na planszy, funkcje pomocnicze komputera i animację startową (tę tylko tam, gdzie jest ekran). Nie potrzebują TensorFlow. GitHub Actions uruchamia je w każdym pull requeście razem ze sprawdzeniem składni.

## Status projektu

Stabilny, zmiany są rzadkie. Znane ograniczenia:

- **Damki się nie ruszają.** Pionek, który dojdzie do ostatniego rzędu, dostaje złotą obwódkę, ale potem nie rusza nim ani gracz, ani komputer. Gra nie liczy też damek, gdy sprawdza, kto wygrał.
- Gdy komputer nie ma dozwolonego ruchu, jego kolej się nie kończy i gra nie ogłasza zwycięzcy.
- Pobrany zbiór partii nie jest jeszcze używany do treningu.
- Nie można cofnąć ruchu, zacząć od nowa bez zamykania okna ani zapisać gry.

## Licencja

MIT, zobacz [LICENSE](LICENSE).
