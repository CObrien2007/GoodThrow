"""GoodThrow: a minimal, futuristic two-player darts counter for 301 and 501.

Run with:  python3 goodthrow.py
Requires only the Python standard library (tkinter).
"""

import math
import sys
import tkinter as tk
import tkinter.font as tkfont


# ======================================================================
# Darts rules (unchanged logic from the original app)
# ======================================================================
IMPOSSIBLE = {163, 166, 169, 172, 173, 175, 176, 178, 179}

singles = [(str(n), n) for n in range(20, 0, -1)]
trebles = [(f"T{n}", n * 3) for n in range(20, 0, -1)]
doubles = [(f"D{n}", n * 2) for n in range(20, 0, -1)]
bulls = [("25", 25), ("Bull", 50)]

FINISHES = {value: name for name, value in doubles}
FINISHES[50] = "Bull"


def find_route(score, darts):
    if darts == 1:
        return [FINISHES[score]] if score in FINISHES else None
    if darts == 2:
        choices = singles + trebles + bulls + doubles
    else:
        choices = trebles + singles + bulls + doubles
    for name, value in choices:
        rest = find_route(score - value, darts - 1)
        if rest:
            return [name] + rest
    return None


def checkout(score):
    for darts in (1, 2, 3):
        route = find_route(score, darts)
        if route:
            return route
    return None


# ======================================================================
# Theme
# ======================================================================
APP_NAME = "GoodThrow"
WINDOW_W, WINDOW_H = 960, 680

BG = "#080B10"
SURFACE = "#10151D"
SURFACE_2 = "#161D29"
BORDER = "#232D3A"
BORDER_HOVER = "#3A485B"
TEXT = "#F3F6FA"
MUTED = "#7E8A9B"
DIM = "#5C697B"
ACCENT = "#D9FF4A"
ACCENT_HOVER = "#EBFF8F"
ON_ACCENT = "#0A0E06"
DANGER = "#FF6B6B"

SANS_FAMILY = "Arial"
MONO_FAMILY = "Courier"


def configure_fonts(root):
    global SANS_FAMILY, MONO_FAMILY
    available = set(tkfont.families(root))

    def pick(candidates, fallback):
        for name in candidates:
            if name in available:
                return name
        return fallback

    SANS_FAMILY = pick(
        ["Inter", "SF Pro Display", "Segoe UI", "Helvetica Neue", "Avenir Next",
         "Liberation Sans", "DejaVu Sans", "Arial"],
        "Arial",
    )
    MONO_FAMILY = pick(
        ["JetBrains Mono", "Cascadia Mono", "SF Mono", "Consolas",
         "DejaVu Sans Mono", "Menlo", "Courier New"],
        "Courier",
    )


def sans(size, bold=False):
    return (SANS_FAMILY, size, "bold") if bold else (SANS_FAMILY, size)


def mono(size, bold=False):
    return (MONO_FAMILY, size, "bold") if bold else (MONO_FAMILY, size)


# ======================================================================
# Custom drawn widgets
# ======================================================================
def draw_round_rect(canvas, x, y, w, h, radius, fill, outline, width=1, steps=6, tags=None):
    """Draw a crisp rounded rectangle using a sampled polygon."""
    x1, y1, x2, y2 = x, y, x + w, y + h
    r = max(0.0, min(radius, w / 2.0, h / 2.0))
    pts = []
    corners = (
        (x2 - r, y1 + r, -90),
        (x2 - r, y2 - r, 0),
        (x1 + r, y2 - r, 90),
        (x1 + r, y1 + r, 180),
    )
    for cx, cy, start in corners:
        for i in range(steps + 1):
            a = math.radians(start + 90.0 * i / steps)
            pts.extend((cx + r * math.cos(a), cy + r * math.sin(a)))
    kwargs = {"fill": fill, "outline": outline, "width": width}
    if tags:
        kwargs["tags"] = tags
    return canvas.create_polygon(pts, **kwargs)


class RoundedButton(tk.Canvas):
    def __init__(self, parent, text, command=None, width=150, height=44, radius=12, *,
                 fill=SURFACE_2, hover_fill="#1D2735", outline=BORDER, hover_outline=BORDER_HOVER,
                 text_color=TEXT, hover_text_color=TEXT, disabled_text=DIM,
                 font=None, bg=BG, takefocus=1):
        super().__init__(parent, width=width, height=height, bg=bg, highlightthickness=0,
                         bd=0, cursor="hand2", takefocus=takefocus)
        self._command = command
        self._bw, self._bh = width, height
        self._radius = radius
        self._colors = {
            "fill": fill, "hover_fill": hover_fill, "outline": outline,
            "hover_outline": hover_outline, "text": text_color,
            "hover_text": hover_text_color, "disabled_text": disabled_text,
        }
        self._font = font or mono(10, True)
        self._text = text
        self._hover = False
        self._focused = False
        self._enabled = True
        self._shape = None
        self._label = None
        self._draw()
        self.bind("<Enter>", lambda e: self._set_hover(True))
        self.bind("<Leave>", lambda e: self._set_hover(False))
        self.bind("<Button-1>", self._on_click)
        self.bind("<FocusIn>", lambda e: self._set_focus(True))
        self.bind("<FocusOut>", lambda e: self._set_focus(False))
        self.bind("<Return>", self._on_click)
        self.bind("<space>", self._on_click)

    def _draw(self):
        c = self._colors
        hot = self._enabled and (self._hover or self._focused)
        fill = c["hover_fill"] if hot else c["fill"]
        outline = c["hover_outline"] if hot else c["outline"]
        fg = c["hover_text"] if hot else c["text"]
        if not self._enabled:
            fill, outline, fg = c["fill"], c["outline"], c["disabled_text"]
        self.delete("all")
        draw_round_rect(self, 0, 0, self._bw, self._bh, self._radius, fill, outline, 1)
        self._label = self.create_text(self._bw / 2, self._bh / 2 + 0.5, text=self._text,
                                       fill=fg, font=self._font)

    def _set_hover(self, value):
        self._hover = value
        self._draw()

    def _set_focus(self, value):
        self._focused = value
        self._draw()

    def _on_click(self, event=None):
        if self._enabled and self._command:
            self._command()
        return "break"

    def set_enabled(self, enabled):
        self._enabled = bool(enabled)
        self.configure(cursor="hand2" if self._enabled else "arrow")
        self._draw()


def primary_button(parent, text, command, width=190, height=58, radius=14, bg=BG, font=None):
    return RoundedButton(
        parent, text, command, width=width, height=height, radius=radius,
        fill=ACCENT, hover_fill=ACCENT_HOVER, outline=ACCENT, hover_outline=ACCENT_HOVER,
        text_color=ON_ACCENT, hover_text_color=ON_ACCENT, font=font or mono(11, True), bg=bg,
    )


def ghost_button(parent, text, command, width=96, height=34, radius=10, bg=BG, font=None):
    return RoundedButton(
        parent, text, command, width=width, height=height, radius=radius,
        fill=SURFACE, hover_fill="#18212D", outline=BORDER, hover_outline=BORDER_HOVER,
        text_color=MUTED, hover_text_color=TEXT, font=font or mono(9, True), bg=bg,
    )


class LogoCanvas(tk.Canvas):
    """Minimal segmented dartboard mark for the home screen."""

    def __init__(self, parent, size=124, bg=BG):
        super().__init__(parent, width=size, height=size, bg=bg, highlightthickness=0, bd=0)
        c = size / 2.0
        r = size / 2.0 - 4
        self.create_oval(c - r, c - r, c + r, c + r, outline="#263243", width=2)
        self.create_oval(c - 42, c - 42, c + 42, c + 42, outline=BORDER, width=1)
        for i in range(20):
            a = math.radians(-90 + i * 18)
            major = (i % 5 == 0)
            r1 = 44
            self.create_line(c + math.cos(a) * r1, c + math.sin(a) * r1,
                             c + math.cos(a) * (r - 1), c + math.sin(a) * (r - 1),
                             fill=ACCENT if major else "#2D394A", width=2 if major else 1)
        self.create_oval(c - 22, c - 22, c + 22, c + 22, outline="#2D394A", width=1)
        self.create_oval(c - 7, c - 7, c + 7, c + 7, fill=ACCENT, outline="")
        self.create_oval(c - 2.4, c - 2.4, c + 2.4, c + 2.4, fill=BG, outline="")


class HomeCard(tk.Canvas):
    """Large selectable mode card on the home screen."""

    def __init__(self, parent, mode, tag, copy, key, command, width=336, height=238):
        super().__init__(parent, width=336, height=238, bg=BG, highlightthickness=0,
                         bd=0, cursor="hand2", takefocus=1)
        self._bw, self._bh = width, height
        self._mode = mode
        self._tag = tag
        self._copy = copy
        self._key = key
        self._command = command
        self._hover = False
        self._focused = False
        self._draw()
        self.bind("<Enter>", lambda e: self._set_hover(True))
        self.bind("<Leave>", lambda e: self._set_hover(False))
        self.bind("<Button-1>", self._on_click)
        self.bind("<FocusIn>", lambda e: self._set_focus(True))
        self.bind("<FocusOut>", lambda e: self._set_focus(False))
        self.bind("<Return>", self._on_click)
        self.bind("<space>", self._on_click)

    def _draw(self):
        w, h = self._bw, self._bh
        hot = self._hover or self._focused
        self.delete("all")
        draw_round_rect(self, 1, 1, w - 2, h - 2, 20, "#131A26" if hot else SURFACE,
                        ACCENT if hot else BORDER, 2 if hot else 1)
        self.create_text(28, 30, text=self._tag, anchor="w", fill=MUTED, font=mono(9, True))
        self.create_text(w - 28, 30, text="→", anchor="e", fill=ACCENT if hot else DIM,
                         font=mono(15, True))
        self.create_text(26, 52, text=str(self._mode), anchor="nw",
                         fill=ACCENT if hot else TEXT, font=mono(54, True))
        self.create_text(28, 148, text=self._copy, anchor="nw", fill=MUTED,
                         font=sans(12), width=w - 56)
        self.create_line(28, 190, w - 28, 190, fill=BORDER)
        self.create_text(28, 211, text="START GAME", anchor="w", fill=ACCENT, font=mono(9, True))
        self.create_text(w - 28, 211, text="KEY " + self._key, anchor="e", fill=DIM, font=mono(9, True))

    def _set_hover(self, value):
        self._hover = value
        self._draw()

    def _set_focus(self, value):
        self._focused = value
        self._draw()

    def _on_click(self, event=None):
        self.focus_set()
        if self._command:
            self._command()
        return "break"


# ======================================================================
# Home screen
# ======================================================================
class HomeScreen(tk.Frame):
    def __init__(self, app, parent):
        super().__init__(parent, bg=BG, width=WINDOW_W, height=WINDOW_H)
        self.app = app
        self.visible = False

        LogoCanvas(self, size=124).place(x=(WINDOW_W - 124) // 2, y=52)

        tk.Label(self, text="DOUBLE-OUT DARTS", bg=BG, fg=MUTED, font=mono(9, True)
                 ).place(relx=0.5, y=200, anchor="center")

        word = tk.Frame(self, bg=BG)
        tk.Label(word, text="Good", bg=BG, fg=TEXT, font=sans(50, True),
                 padx=0, pady=0, bd=0, highlightthickness=0).pack(side="left")
        tk.Label(word, text="Throw", bg=BG, fg=ACCENT, font=sans(50, True),
                 padx=0, pady=0, bd=0, highlightthickness=0).pack(side="left")
        word.place(relx=0.5, y=220, anchor="n")

        tk.Label(self, text="Pick your leg. Step up. Finish on a double.", bg=BG, fg=MUTED,
                 font=sans(13)).place(relx=0.5, y=322, anchor="center")

        self.card_301 = HomeCard(
            self, 301, "QUICK LEG", "Fast route. Short finishes.", "3",
            lambda: app.start_game(301))
        self.card_301.place(x=130, y=380)

        self.card_501 = HomeCard(
            self, 501, "CLASSIC LEG", "Full distance. The real test.", "5",
            lambda: app.start_game(501))
        self.card_501.place(x=494, y=380)

        tk.Label(self, text="SELECT A MODE   ·   PRESS 3 OR 5", bg=BG, fg=DIM, font=mono(9)
                 ).place(relx=0.5, y=646, anchor="center")


# ======================================================================
# Game screen
# ======================================================================
class PlayerCard(tk.Canvas):
    def __init__(self, parent, game, index, width=432, height=250):
        super().__init__(parent, width=width, height=height, bg=BG, highlightthickness=0, bd=0)
        self.game = game
        self.index = index
        self.w, self.h = width, height
        self.var = tk.StringVar(value=f"Player {index + 1}")
        self.var.trace_add("write", self._name_changed)
        self.entry = tk.Entry(
            self, textvariable=self.var, font=sans(15), bg=SURFACE, fg=TEXT,
            insertbackground=ACCENT, relief="flat", highlightthickness=0, bd=0,
            justify="left", selectbackground="#2E4057", selectforeground=TEXT,
        )
        self._entry_win = self.create_window(24, 38, anchor="nw", window=self.entry,
                                              width=width - 48, height=32)
        self._score = 501
        self.set_state(501, False)

    def _name_changed(self, *args):
        if self.game is not None and self.game.visible:
            self.game.refresh_prompt()

    def set_state(self, score, active, winner=False):
        self._score = score
        self.delete("dyn")
        border = ACCENT if (active or winner) else BORDER
        width = 2 if (active or winner) else 1
        draw_round_rect(self, 1, 1, self.w - 2, self.h - 2, 20, SURFACE, border, width, tags=("dyn", "bgshape"))
        self.tag_lower("bgshape")

        self.create_text(28, 24, text=f"PLAYER {self.index + 1}", anchor="w",
                         fill=MUTED, font=mono(9, True), tags="dyn")
        status = "WINNER" if winner else ("TO THROW" if active else "WAITING")
        st_color = ACCENT if (active or winner) else DIM
        st_id = self.create_text(self.w - 28, 24, text=status, anchor="e",
                                 fill=st_color, font=mono(9, True), tags="dyn")
        bbox = self.bbox(st_id)
        if bbox:
            dot_x = bbox[0] - 10
            self.create_oval(dot_x - 3.5, 20.5, dot_x + 3.5, 27.5, fill=st_color,
                             outline="", tags="dyn")

        self.create_line(28, 86, self.w - 28, 86, fill="#1D2734", tags="dyn")
        score_color = TEXT if (active or winner) else "#8C99AB"
        self.create_text(self.w - 26, 96, text=str(score), anchor="ne",
                         fill=score_color, font=mono(66, True), tags="dyn")
        self.create_text(28, 210, text="REMAINING", anchor="w", fill=DIM,
                         font=mono(9, True), tags="dyn")

    def set_editable_visual(self, active):
        self.entry.configure(fg=TEXT if active else MUTED)


class GameScreen(tk.Frame):
    def __init__(self, app, parent):
        super().__init__(parent, bg=BG, width=WINDOW_W, height=WINDOW_H)
        self.app = app
        self.visible = False
        self.start_score = 501
        self.scores = [501, 501]
        self.current = 0
        self.game_over = False
        self.winner = None
        self.message = ""
        self.message_kind = "muted"

        self._chip_font = tkfont.Font(family=MONO_FAMILY, size=12, weight="bold")
        self.entry_var = tk.StringVar()

        # ---- header ----
        header = tk.Frame(self, bg=BG)
        header.place(x=36, y=22, width=888, height=42)
        brand = tk.Frame(header, bg=BG)
        brand.pack(side="left")
        tk.Label(brand, text="Good", bg=BG, fg=TEXT, font=sans(19, True),
                 padx=0, pady=0, bd=0, highlightthickness=0).pack(side="left")
        tk.Label(brand, text="Throw", bg=BG, fg=ACCENT, font=sans(19, True),
                 padx=0, pady=0, bd=0, highlightthickness=0).pack(side="left")
        self.mode_chip = tk.Label(header, text="501", bg=SURFACE, fg=ACCENT, font=mono(10, True),
                                  padx=11, pady=5, highlightthickness=1,
                                  highlightbackground=BORDER)
        self.mode_chip.pack(side="left", padx=(14, 0))

        self.new_btn = ghost_button(header, "NEW GAME", self.reset_game, width=100, height=34,
                                    radius=10, bg=BG, font=mono(9, True))
        self.new_btn.pack(side="right")
        self.home_btn = ghost_button(header, "HOME", app.show_home, width=78, height=34,
                                     radius=10, bg=BG, font=mono(9, True))
        self.home_btn.pack(side="right", padx=(0, 8))

        # ---- player cards ----
        self.cards = [PlayerCard(self, self, 0), PlayerCard(self, self, 1)]
        self.cards[0].place(x=36, y=82)
        self.cards[1].place(x=492, y=82)

        # ---- action panel ----
        self.panel = tk.Canvas(self, width=888, height=248, bg=BG, highlightthickness=0, bd=0)
        self.panel.place(x=36, y=352)
        draw_round_rect(self.panel, 1, 1, 886, 246, 20, SURFACE, BORDER, 1)

        self.panel.create_text(28, 25, text="CHECKOUT ROUTE", anchor="w", fill=MUTED,
                               font=mono(9, True))
        self.prompt_id = self.panel.create_text(860, 25, text="", anchor="e", fill=TEXT,
                                                font=sans(12))
        self.panel.create_line(28, 98, 860, 98, fill=BORDER)
        self.panel.create_text(28, 118, text="VISIT TOTAL", anchor="w", fill=MUTED,
                               font=mono(9, True))

        self.input_wrap = tk.Frame(self.panel, bg=SURFACE_2, highlightthickness=2,
                                   highlightbackground=BORDER, highlightcolor=ACCENT, bd=0)
        self.entry = tk.Entry(
            self.input_wrap, textvariable=self.entry_var, font=mono(28, True),
            bg=SURFACE_2, fg=TEXT, insertbackground=ACCENT, relief="flat",
            highlightthickness=0, bd=0, justify="center", width=5,
            disabledbackground=SURFACE_2, disabledforeground=DIM,
            selectbackground="#2E4057", selectforeground=TEXT,
        )
        self.entry.pack(fill="both", expand=True, padx=10, pady=7)
        self.entry.bind("<Return>", self._on_return)
        self.entry.bind("<KP_Enter>", self._on_return)
        self.entry.bind("<FocusIn>", lambda e: self.input_wrap.configure(highlightbackground=ACCENT))
        self.entry.bind("<FocusOut>", lambda e: self.input_wrap.configure(highlightbackground=BORDER))
        self.panel.create_window(28, 135, anchor="nw", window=self.input_wrap, width=196, height=62)

        self.submit_btn = primary_button(self.panel, "ENTER SCORE", self.submit, width=190,
                                         height=58, radius=14, bg=SURFACE, font=mono(11, True))
        self.panel.create_window(238, 137, anchor="nw", window=self.submit_btn, width=190, height=58)

        self.msg_id = self.panel.create_text(456, 166, text="", anchor="w", fill=MUTED,
                                             font=sans(12), width=396)

        # ---- footer ----
        footer = tk.Frame(self, bg=BG)
        footer.place(x=36, y=628, width=888, height=24)
        tk.Label(footer, text="DOUBLE OUT   ·   3 DARTS PER VISIT", bg=BG, fg=DIM,
                 font=mono(9)).pack(side="left")
        tk.Label(footer, text="ENTER TO SUBMIT", bg=BG, fg=DIM, font=mono(9)).pack(side="right")

    # ---------- helpers ----------
    def player_name(self, index):
        name = self.cards[index].var.get().strip()
        return name if name else f"Player {index + 1}"

    @staticmethod
    def short_name(name, limit=24):
        return name if len(name) <= limit else name[:limit - 1].rstrip() + "…"

    def _on_return(self, event=None):
        self.submit()
        return "break"

    def set_message(self, text, kind="muted"):
        self.message = text
        self.message_kind = kind
        colors = {"muted": MUTED, "danger": DANGER, "good": ACCENT}
        self.panel.itemconfig(self.msg_id, text=text, fill=colors.get(kind, MUTED))

    def refresh_prompt(self):
        if self.visible and not self.game_over:
            self.panel.itemconfig(self.prompt_id,
                                  text=f"{self.short_name(self.player_name(self.current))} to throw")

    def _draw_chips(self, route, score=None):
        self.panel.delete("chips")
        if not route:
            label = f"No checkout from {score}" if score is not None else "No checkout from here"
            self.panel.create_text(28, 61, text=label, anchor="w",
                                   fill=MUTED, font=sans(12), tags="chips")
            return
        x, y, h = 28, 44, 34
        for i, dart in enumerate(route):
            final = (i == len(route) - 1)
            cw = max(54, self._chip_font.measure(dart) + 28)
            fill = ACCENT if final else "#18212D"
            outline = ACCENT if final else "#2E3B4D"
            fg = ON_ACCENT if final else TEXT
            draw_round_rect(self.panel, x, y, cw, h, 9, fill, outline, 1, tags="chips")
            self.panel.create_text(x + cw / 2, y + h / 2 + 0.5, text=dart, fill=fg,
                                   font=mono(12, True), tags="chips")
            x += cw
            if i < len(route) - 1:
                self.panel.create_text(x + 16, y + h / 2 + 0.5, text="→", fill=DIM,
                                       font=sans(12), tags="chips")
                x += 32

    # ---------- game flow ----------
    def new_game(self, start_score=None):
        if start_score is not None:
            self.start_score = start_score
        self.scores = [self.start_score, self.start_score]
        self.current = 0
        self.game_over = False
        self.winner = None
        self.message = ""
        self.message_kind = "muted"
        self.entry_var.set("")
        self.entry.configure(state="normal")
        self.submit_btn.set_enabled(True)
        self.update_screen()

    def reset_game(self):
        self.new_game()

    def update_screen(self):
        self.mode_chip.configure(text=str(self.start_score))
        for i, card in enumerate(self.cards):
            if self.game_over:
                active = (i == self.winner)
                card.set_state(self.scores[i], active=active, winner=active)
                card.set_editable_visual(active)
            else:
                active = (i == self.current)
                card.set_state(self.scores[i], active=active)
                card.set_editable_visual(active)

        if self.game_over:
            self.panel.itemconfig(self.prompt_id, text="Leg complete", fill=ACCENT)
            self.panel.delete("chips")
            self.panel.create_text(28, 61, text="Checked out", anchor="w", fill=ACCENT,
                                   font=sans(12, True), tags="chips")
            self.entry.configure(state="disabled")
            self.submit_btn.set_enabled(False)
        else:
            self.panel.itemconfig(self.prompt_id,
                                  text=f"{self.short_name(self.player_name(self.current))} to throw",
                                  fill=TEXT)
            self.panel.delete("chips")
            score = self.scores[self.current]
            self._draw_chips(checkout(score), score)
            self.entry.configure(state="normal")
            self.submit_btn.set_enabled(True)

        colors = {"muted": MUTED, "danger": DANGER, "good": ACCENT}
        self.panel.itemconfig(self.msg_id, text=self.message,
                              fill=colors.get(self.message_kind, MUTED))
        self.entry_var.set("")
        if not self.game_over:
            self.entry.focus_set()

    def submit(self):
        if self.game_over:
            return
        text = self.entry_var.get().strip()
        if not text.isdecimal() or int(text) > 180 or int(text) in IMPOSSIBLE:
            self.set_message("That's not a possible score. Enter 0-180, excluding impossible totals.",
                             "danger")
            self.entry.focus_set()
            self.entry.selection_range(0, tk.END)
            return

        visit = int(text)
        score = self.scores[self.current]
        left = score - visit
        name = self.player_name(self.current)

        if left == 0 and checkout(score):
            if self.app.modal(
                "CHECKOUT",
                f"Did {self.short_name(name)} finish on a double?",
                "Confirm the leg only if the final dart was a double or the bull (50).",
                "YES, GAME SHOT", "NO, IT'S A BUST",
            ):
                self.scores[self.current] = 0
                self.game_over = True
                self.winner = self.current
                self.set_message(f"{self.short_name(name)} finishes on a double!", "good")
                self.update_screen()
                self.after(80, lambda: self.show_winner(self.short_name(name)))
                return
            # Answered "no": same result as the original app, the score stays put.
            self.set_message(f"{self.short_name(name)} is bust! {score} remains.", "danger")
        elif left < 2:
            self.set_message(f"{self.short_name(name)} is bust! {score} remains.", "danger")
        else:
            self.scores[self.current] = left
            self.set_message(f"{self.short_name(name)} scored {visit}.", "muted")

        self.current = 1 - self.current
        self.update_screen()

    def show_winner(self, name):
        again = self.app.modal(
            "GAME SHOT",
            f"{name} wins the leg!",
            f"{self.start_score} checked out on a double.",
            "PLAY AGAIN", "HOME",
        )
        if again:
            self.new_game()
        else:
            self.app.show_home()


# ======================================================================
# Application
# ======================================================================
class GoodThrowApp:
    def __init__(self, window):
        self.window = window
        configure_fonts(window)
        window.title(APP_NAME)
        window.configure(bg=BG)
        window.resizable(False, False)

        self.home = HomeScreen(self, window)
        self.game = GameScreen(self, window)

        window.update_idletasks()
        sw, sh = window.winfo_screenwidth(), window.winfo_screenheight()
        x = max(0, (sw - WINDOW_W) // 2)
        y = max(0, (sh - WINDOW_H) // 2)
        window.geometry(f"{WINDOW_W}x{WINDOW_H}+{x}+{y}")

        self._enable_dark_title_bar()
        self.show_home()
        window.bind("<Key>", self._on_key)

    def _enable_dark_title_bar(self):
        """Ask Windows 10/11 for a dark title bar; harmless elsewhere."""
        if sys.platform != "win32":
            return
        try:
            import ctypes
            hwnd = ctypes.windll.user32.GetParent(self.window.winfo_id())
            value = ctypes.c_int(1)
            for attr in (20, 19):
                ctypes.windll.dwmapi.DwmSetWindowAttribute(
                    hwnd, attr, ctypes.byref(value), ctypes.sizeof(value))
        except Exception:
            pass

    def show_home(self):
        self.game.place_forget()
        self.game.visible = False
        self.home.place(x=0, y=0, width=WINDOW_W, height=WINDOW_H)
        self.home.visible = True
        self.home.focus_set()

    def start_game(self, start_score):
        self.home.place_forget()
        self.home.visible = False
        self.game.place(x=0, y=0, width=WINDOW_W, height=WINDOW_H)
        self.game.visible = True
        self.game.new_game(start_score)
        self.window.after(40, self.game.entry.focus_set)

    def _on_key(self, event):
        if not self.home.visible:
            return
        if event.keysym in ("3", "KP_3"):
            self.start_game(301)
        elif event.keysym in ("5", "KP_5"):
            self.start_game(501)
        elif event.keysym == "Escape":
            self.window.destroy()

    def modal(self, eyebrow, title, body, primary_text, secondary_text):
        """Styled two-choice dialog. Returns True for the primary choice."""
        parent = self.window
        dlg = tk.Toplevel(parent)
        dlg.withdraw()
        dlg.overrideredirect(True)
        dlg.configure(bg=BORDER)
        dlg.transient(parent)
        w, h = 448, 240
        parent.update_idletasks()
        px = parent.winfo_rootx() + (parent.winfo_width() - w) // 2
        py = parent.winfo_rooty() + (parent.winfo_height() - h) // 2
        dlg.geometry(f"{w}x{h}+{px}+{py}")

        inner = tk.Frame(dlg, bg=BG)
        inner.pack(fill="both", expand=True, padx=1, pady=1)
        content = tk.Frame(inner, bg=BG)
        content.place(x=30, y=24, width=w - 60, height=h - 100)
        tk.Label(content, text=eyebrow, bg=BG, fg=ACCENT, font=mono(9, True)).pack(anchor="w")
        tk.Label(content, text=title, bg=BG, fg=TEXT, font=sans(19, True),
                 wraplength=w - 64, justify="left").pack(anchor="w", pady=(8, 6))
        tk.Label(content, text=body, bg=BG, fg=MUTED, font=sans(11),
                 wraplength=w - 64, justify="left").pack(anchor="w")

        result = {"value": False}
        btnrow = tk.Frame(inner, bg=BG)
        btnrow.place(x=30, y=h - 64, width=w - 60, height=42)

        def choose(value):
            result["value"] = value
            dlg.destroy()

        primary_btn = primary_button(btnrow, primary_text, lambda: choose(True), width=180,
                                     height=42, radius=11, bg=BG, font=mono(9, True))
        primary_btn.pack(side="right")
        ghost_btn = ghost_button(btnrow, secondary_text, lambda: choose(False), width=146,
                                 height=42, radius=11, bg=BG, font=mono(9, True))
        ghost_btn.pack(side="right", padx=(0, 10))

        dlg.bind("<Return>", lambda e: choose(True))
        dlg.bind("<KP_Enter>", lambda e: choose(True))
        dlg.bind("<Escape>", lambda e: choose(False))
        dlg.deiconify()
        dlg.update_idletasks()
        try:
            dlg.grab_set()
        except tk.TclError:
            pass
        dlg.focus_force()
        parent.wait_window(dlg)
        return result["value"]


def main():
    window = tk.Tk()
    GoodThrowApp(window)
    window.mainloop()


if __name__ == "__main__":
    main()
