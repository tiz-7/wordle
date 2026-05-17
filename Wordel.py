import tkinter as tk
from tkinter import messagebox
import random, string

WORD_LIST = [
    "apple", "brave", "crane", "dress", "eagle", "fable", "grace", "haste",
    "infer", "jazzy", "kneel", "lemon", "maple", "niche", "ocean", "plumb",
    "query", "raise", "shelf", "tribe", "umbra", "vivid", "wrath", "xenon",
    "yacht", "zebra", "ample", "blend", "crisp", "drive", "elder", "flint",
    "globe", "hinge", "ivory", "jewel", "knack", "lunar", "merge", "nymph",
    "orbit", "plank", "quill", "raven", "snare", "tiger", "ultra", "vault",
    "whirl", "young", "zonal", "abode", "blaze", "chord", "dwell", "ember",
    "flame", "grant", "humid", "irony", "joust", "karma", "lance", "moist",
    "nerve", "optic", "prism", "quirk", "rivet", "slant", "thyme", "zilch",
    "vigor", "weave", "yearn", "aloft", "brisk", "cloak", "depot", "equip",
    "finch", "gloom", "hazel", "ideal", "joker", "knave", "light", "mural",
    "nudge", "ozone", "piano", "quart", "resin", "scout", "tulip", "vapor",
    "witch", "yield", "zesty", "stomp", "crave", "glide", "perch", "swamp",
]

BG                 = "#121213"
TILE_EMPTY         = "#121213"
TILE_BORDER_EMPTY  = "#3a3a3c"
TILE_BORDER_FILLED = "#565758"
GREEN              = "#538d4e"
YELLOW             = "#b59f3b"
GRAY               = "#3a3a3c"
WHITE              = "#ffffff"
KEY_BG             = "#818384"
COLOR_MAP          = {"green": GREEN, "yellow": YELLOW, "gray": GRAY}
COLOR_PRIORITY     = {"green": 3, "yellow": 2, "gray": 1}

ROWS = 6
COLS = 5

KB_ROWS = [
    list("QWERTYUIOP"),
    list("ASDFGHJKL"),
    ["ENTER"] + list("ZXCVBNM") + ["⌫"],
]


class WordleGame(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("WORDLE")
        self.configure(bg=BG)
        self.minsize(340, 520)
        self.geometry("500x700")
        self.resizable(True, True)

        self.target        = random.choice(WORD_LIST).upper()
        self.current_row   = 0
        self.current_col   = 0
        self.current_guess = []
        self.game_over     = False
        self._rjob         = None

        # Use a single Canvas that fills the window — we draw everything on it.
        self.canvas = tk.Canvas(self, bg=BG, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", self._on_resize)
        self.bind("<Key>", self._on_key)

        # Storage for canvas item IDs
        self._tile_rects  = []   # [r][c] rectangle id
        self._tile_texts  = []   # [r][c] text id
        self._tile_colors = []   # [r][c] current fill color
        self._key_rects   = {}   # key -> rect id
        self._key_texts   = {}   # key -> text id
        self._key_colors  = {}   # key -> current color
        self._msg_text    = None
        self._title_text  = None
        self._sep_line    = None

        self._drawn = False

    # ─── layout math ──────────────────────────────────────────────────────────

    def _dims(self):
        W = self.canvas.winfo_width()  or 500
        H = self.canvas.winfo_height() or 700

        pad   = W * 0.04          # side padding
        inner = W - 2 * pad

        # Title area
        title_h = H * 0.09
        sep_y   = title_h + H * 0.01

        # Grid: 6 rows of tiles, each tile is square
        grid_top = sep_y + H * 0.02
        grid_bot = H * 0.60       # grid occupies top 60% of height
        grid_h   = grid_bot - grid_top
        gap_t    = H * 0.006      # gap between tiles
        tile_sz  = min(inner / COLS - gap_t, grid_h / ROWS - gap_t)
        tile_sz  = max(tile_sz, 20)

        grid_w   = COLS * tile_sz + (COLS - 1) * gap_t
        grid_x0  = (W - grid_w) / 2

        # Message
        msg_y = grid_bot + H * 0.015

        # Keyboard: sits between msg and bottom
        kb_top = msg_y + H * 0.04
        kb_bot = H - H * 0.025
        kb_h   = kb_bot - kb_top           # total height for 3 key rows
        key_rows = 3
        gap_k    = H * 0.005
        key_h    = (kb_h - (key_rows - 1) * gap_k) / key_rows
        key_h    = max(key_h, 18)

        # Normal key width: fit 10 keys in inner width row 1
        gap_kx   = W * 0.008
        key_w    = (inner - 9 * gap_kx) / 10
        key_w    = max(key_w, 18)

        title_font = max(int(W * 0.055), 14)
        tile_font  = max(int(tile_sz * 0.45), 10)
        key_font   = max(int(key_h * 0.42), 9)
        msg_font   = max(int(H * 0.022), 10)

        return dict(
            W=W, H=H, pad=pad,
            title_h=title_h, sep_y=sep_y,
            grid_top=grid_top, grid_bot=grid_bot,
            tile_sz=tile_sz, gap_t=gap_t,
            grid_x0=grid_x0,
            msg_y=msg_y,
            kb_top=kb_top, key_h=key_h, gap_k=gap_k,
            key_w=key_w, gap_kx=gap_kx,
            title_font=title_font, tile_font=tile_font,
            key_font=key_font, msg_font=msg_font,
        )

    # ─── (re)draw everything ──────────────────────────────────────────────────

    def _draw(self):
        c  = self.canvas
        c.delete("all")
        self._tile_rects  = []
        self._tile_texts  = []
        self._tile_colors = []
        self._key_rects   = {}
        self._key_texts   = {}

        d = self._dims()
        W, H = d["W"], d["H"]

        # Title
        self._title_text = c.create_text(
            W/2, d["title_h"]/2,
            text="WORDLE",
            fill=WHITE,
            font=("Helvetica Neue", d["title_font"], "bold"))

        # Separator
        self._sep_line = c.create_line(
            d["pad"], d["sep_y"], W - d["pad"], d["sep_y"],
            fill="#3a3a3c", width=1)

        # Tile grid
        for r in range(ROWS):
            row_rects  = []
            row_texts  = []
            row_colors = []
            for col in range(COLS):
                x0 = d["grid_x0"] + col * (d["tile_sz"] + d["gap_t"])
                y0 = d["grid_top"] + r   * (d["tile_sz"] + d["gap_t"])
                x1 = x0 + d["tile_sz"]
                y1 = y0 + d["tile_sz"]
                rid = c.create_rectangle(
                    x0, y0, x1, y1,
                    fill=TILE_EMPTY, outline=TILE_BORDER_EMPTY, width=2)
                tid = c.create_text(
                    (x0+x1)/2, (y0+y1)/2,
                    text="",
                    fill=WHITE,
                    font=("Helvetica Neue", d["tile_font"], "bold"))
                row_rects.append(rid)
                row_texts.append(tid)
                row_colors.append(TILE_EMPTY)
            self._tile_rects.append(row_rects)
            self._tile_texts.append(row_texts)
            self._tile_colors.append(row_colors)

        # Restore current tile state
        self._restore_tiles()

        # Message
        self._msg_text = c.create_text(
            W/2, d["msg_y"],
            text=getattr(self, "_msg", ""),
            fill=WHITE,
            font=("Helvetica Neue", d["msg_font"], "bold"))

        # Keyboard
        for ri, keys in enumerate(KB_ROWS):
            y0 = d["kb_top"] + ri * (d["key_h"] + d["gap_k"])
            y1 = y0 + d["key_h"]

            # total width of this row
            n_norm = sum(1 for k in keys if k not in ("ENTER", "⌫"))
            n_wide = sum(1 for k in keys if k in ("ENTER", "⌫"))
            wide_w = d["key_w"] * 1.6
            row_total = n_norm * d["key_w"] + n_wide * wide_w + (len(keys)-1) * d["gap_kx"]
            x = (W - row_total) / 2

            for key in keys:
                kw = wide_w if key in ("ENTER", "⌫") else d["key_w"]
                x1 = x + kw
                col = self._key_colors.get(key, KEY_BG)
                rid = c.create_rectangle(
                    x, y0, x1, y1,
                    fill=col, outline="", width=0)
                tid = c.create_text(
                    (x+x1)/2, (y0+y1)/2,
                    text=key,
                    fill=WHITE,
                    font=("Helvetica Neue", d["key_font"], "bold"))
                self._key_rects[key] = rid
                self._key_texts[key] = tid

                # bind click
                for item in (rid, tid):
                    c.tag_bind(item, "<Button-1>",
                               lambda e, k=key: self._on_screen_key(k))
                x += kw + d["gap_kx"]

        self._drawn = True

    def _restore_tiles(self):
        """Re-apply letter/color state after a redraw."""
        c = self.canvas
        for r in range(ROWS):
            for col in range(COLS):
                color = self._tile_colors[r][col]
                letter = ""
                if r < self.current_row:
                    pass   # color already set in _tile_colors from reveal
                elif r == self.current_row and col < self.current_col:
                    letter = self.current_guess[col]
                # find stored letter on canvas (stored in _tile_texts list)
                # Re-set color + letter
                rid = self._tile_rects[r][col]
                tid = self._tile_texts[r][col]
                if color == TILE_EMPTY:
                    outline = TILE_BORDER_FILLED if (r == self.current_row and col < self.current_col) else TILE_BORDER_EMPTY
                    c.itemconfig(rid, fill=TILE_EMPTY, outline=outline)
                else:
                    c.itemconfig(rid, fill=color, outline=color)
                c.itemconfig(tid, text=letter)

    # ─── resize ───────────────────────────────────────────────────────────────

    def _on_resize(self, event):
        if self._rjob:
            self.after_cancel(self._rjob)
        self._rjob = self.after(60, self._draw)

    # ─── input ────────────────────────────────────────────────────────────────

    def _on_key(self, event):
        k = event.keysym.upper()
        if k == "RETURN":      self._submit_guess()
        elif k == "BACKSPACE": self._delete_letter()
        elif k in string.ascii_uppercase and len(k) == 1:
            self._add_letter(k)

    def _on_screen_key(self, key):
        if key == "ENTER":   self._submit_guess()
        elif key == "⌫":    self._delete_letter()
        else:                self._add_letter(key)

    def _add_letter(self, letter):
        if self.game_over or self.current_col >= COLS:
            return
        self.current_guess.append(letter)
        rid = self._tile_rects[self.current_row][self.current_col]
        tid = self._tile_texts[self.current_row][self.current_col]
        self.canvas.itemconfig(rid, outline=TILE_BORDER_FILLED)
        self.canvas.itemconfig(tid, text=letter)
        self._pop_tile(self.current_row, self.current_col)
        self.current_col += 1
        self._set_msg("")

    def _delete_letter(self):
        if self.game_over or self.current_col <= 0:
            return
        self.current_col -= 1
        self.current_guess.pop()
        rid = self._tile_rects[self.current_row][self.current_col]
        tid = self._tile_texts[self.current_row][self.current_col]
        self.canvas.itemconfig(rid, outline=TILE_BORDER_EMPTY)
        self.canvas.itemconfig(tid, text="")

    def _submit_guess(self):
        if self.game_over:
            return
        if self.current_col < COLS:
            self._shake_row(self.current_row)
            self._set_msg("Not enough letters")
            return
        guess  = "".join(self.current_guess)
        result = self._evaluate(guess, self.target)
        self._reveal_row(self.current_row, guess, result)

    def _evaluate(self, guess, target):
        result = ["gray"] * COLS
        pool   = list(target)
        used   = [False] * COLS
        for i in range(COLS):
            if guess[i] == target[i]:
                result[i] = "green"; pool[i] = None; used[i] = True
        for i in range(COLS):
            if result[i] == "green": continue
            for j in range(COLS):
                if not used[j] and guess[i] == pool[j]:
                    result[i] = "yellow"; pool[j] = None; break
        return result

    # ─── animations ───────────────────────────────────────────────────────────

    def _pop_tile(self, r, col, step=0):
        if not self._drawn: return
        d  = self._dims()
        ts = d["tile_sz"]
        sizes = [ts, ts * 1.10, ts]
        if step >= len(sizes): return
        sz  = sizes[step]
        rid = self._tile_rects[r][col]
        tid = self._tile_texts[r][col]
        cx  = d["grid_x0"] + col * (ts + d["gap_t"]) + ts/2
        cy  = d["grid_top"] + r  * (ts + d["gap_t"]) + ts/2
        half = sz / 2
        self.canvas.coords(rid, cx-half, cy-half, cx+half, cy+half)
        self.after(55, lambda: self._pop_tile(r, col, step+1))

    def _shake_row(self, row, step=0):
        if not self._drawn: return
        pattern = [6, -12, 12, -12, 12, -6, 0]
        if step >= len(pattern): return
        d   = self._dims()
        ts  = d["tile_sz"]
        off = pattern[step]
        for col in range(COLS):
            rid = self._tile_rects[row][col]
            tid = self._tile_texts[row][col]
            cx  = d["grid_x0"] + col*(ts+d["gap_t"]) + ts/2 + off
            cy  = d["grid_top"] + row*(ts+d["gap_t"]) + ts/2
            half = ts/2
            self.canvas.coords(rid, cx-half, cy-half, cx+half, cy+half)
            self.canvas.coords(tid, cx, cy)
        self.after(45, lambda: self._shake_row(row, step+1))

    def _reveal_row(self, row, guess, result):
        def flip(col):
            if col >= COLS:
                self._after_reveal(row, guess, result)
                return
            color = COLOR_MAP[result[col]]
            rid   = self._tile_rects[row][col]
            self._tile_colors[row][col] = color
            self.canvas.itemconfig(rid, fill=color, outline=color)
            self.after(320, lambda: flip(col+1))
        flip(0)

    def _after_reveal(self, row, guess, result):
        for i, letter in enumerate(guess):
            color = result[i]
            rid   = self._key_rects.get(letter)
            if rid:
                cur = self.canvas.itemcget(rid, "fill")
                cur_pri = max((COLOR_PRIORITY[c] for c, bg in COLOR_MAP.items() if bg == cur), default=0)
                if COLOR_PRIORITY[color] > cur_pri:
                    self._key_colors[letter] = COLOR_MAP[color]
                    self.canvas.itemconfig(rid, fill=COLOR_MAP[color])

        self.current_row  += 1
        self.current_col   = 0
        self.current_guess = []

        if all(r == "green" for r in result):
            msgs = ["Genius!", "Magnificent!", "Impressive!", "Splendid!", "Great!", "Phew!"]
            self._set_msg(msgs[min(row, len(msgs)-1)])
            self.game_over = True
            self.after(1500, self._ask_restart)
        elif self.current_row >= ROWS:
            self._set_msg(f"The word was: {self.target}")
            self.game_over = True
            self.after(2200, self._ask_restart)

    def _set_msg(self, text):
        self._msg = text
        if self._msg_text:
            self.canvas.itemconfig(self._msg_text, text=text)

    # ─── restart ──────────────────────────────────────────────────────────────

    def _ask_restart(self):
        if messagebox.askyesno("Game Over", "Play again?"):
            self._reset()
        else:
            self.destroy()

    def _reset(self):
        self.target        = random.choice(WORD_LIST).upper()
        self.current_row   = 0
        self.current_col   = 0
        self.current_guess = []
        self.game_over     = False
        self._msg          = ""
        self._tile_colors  = [[TILE_EMPTY]*COLS for _ in range(ROWS)]
        self._key_colors   = {}
        self._draw()


if __name__ == "__main__":
    app = WordleGame()
    app.after(100, app._draw)   # draw once window is sized
    app.mainloop()
