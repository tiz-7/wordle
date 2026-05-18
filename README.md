# 🟩 Wordle Clone

A fully playable desktop recreation of the viral word-guessing game **Wordle**, built with Python and Tkinter — no external libraries required.

---

## 🎮 Demo

> Guess the hidden 5-letter word in **6 tries**.  
> Each guess gives colour-coded feedback:

| Colour | Meaning |
|--------|---------|
| 🟩 Green | Correct letter, correct position |
| 🟨 Yellow | Correct letter, wrong position |
| ⬛ Grey | Letter not in the word |

---

## ✨ Features

- **Colour-coded tile feedback** — green, yellow, and grey reveal after each guess
- **On-screen keyboard** — tracks letter states with colour priority (green overrides yellow overrides grey)
- **Tile pop animation** — subtle scale-up effect when a letter is typed
- **Shake animation** — row shakes if a guess has fewer than 5 letters
- **Flip reveal animation** — tiles flip sequentially to reveal results
- **Fully resizable window** — layout recalculates dynamically on any window size
- **Keyboard & mouse input** — type on your keyboard or click the on-screen keys
- **Win/loss messages** — reacts with messages like *"Genius!"* or *"Magnificent!"* based on which attempt you won on
- **Play again prompt** — restart with a new random word after each game

---

## 🛠️ Tech Stack

- **Language:** Python 3
- **GUI:** Tkinter (built-in, no installs needed)
- **Libraries:** `random`, `string`, `tkinter.messagebox` — all standard library

---

## 🚀 How to Run

**Requirements:** Python 3.x (Tkinter is included with standard Python installs)


## 🗂️ Project Structure

```
wordle/
└── Wordel.py    # All game logic, UI, and animations in a single file
```

---

## 🧠 How It Works

The game is built around a single `WordleGame` class that extends `tk.Tk`. All rendering is done on a **Tkinter Canvas** — tiles, keyboard, title, and messages are all canvas items repositioned on every resize event.

**Core logic highlights:**

- **Word evaluation** — a two-pass algorithm correctly handles duplicate letters (first pass marks exact matches, second pass marks misplaced letters from the remaining pool)
- **Keyboard colour priority** — a priority map (`green > yellow > grey`) ensures a key's colour only upgrades, never downgrades
- **Animations** — implemented with recursive `after()` calls (no threading), keeping the UI responsive
- **Responsive layout** — all positions and font sizes are calculated as fractions of window width/height on every `<Configure>` event, with a 60ms debounce



## 🙋 Author

**Srujan Bugata**  
B.Tech CS & Engineering (AI/ML) — PES University, Bengaluru  
[GitHub](https://github.com/tiz-7) • [HackerRank](https://www.hackerrank.com/profile/PES2UG25AM063)
