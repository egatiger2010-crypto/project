import tkinter as tk
from tkinter import ttk
import re
import math
import random
import string
import os
import sys
import json
import hashlib
from datetime import datetime

# ---------- ПУТЬ ДЛЯ .EXE ----------
if getattr(sys, 'frozen', False):
    BASE_DIR = os.path.dirname(sys.executable)
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

SAVE_FILE = os.path.join(BASE_DIR, "passwords.txt")
SETTINGS_FILE = os.path.join(BASE_DIR, "settings.json")
MP_FILE = os.path.join(BASE_DIR, "master.hash")

# ---------- ЗВУК ----------
try:
    import winsound
    HAS_SOUND = True
except ImportError:
    HAS_SOUND = False

def play_sound(kind="ok"):
    if not HAS_SOUND: return
    try:
        if kind == "ok": winsound.Beep(880, 60)
        elif kind == "error": winsound.Beep(300, 120)
        elif kind == "weak": winsound.Beep(200, 150)
        elif kind == "click": winsound.Beep(1200, 25)
    except Exception: pass

# ---------- ДАННЫЕ ----------
COMMON_PASSWORDS = {
    "123456", "password", "12345678", "qwerty", "123456789", "12345", "1234",
    "111111", "1234567", "dragon", "123123", "admin", "abc123", "iloveyou",
    "monkey", "letmein", "welcome", "login", "passw0rd", "master", "hello",
    "shadow", "sunshine", "princess", "football", "baseball", "superman",
    "qazwsx", "1q2w3e4r", "qwerty123", "1q2w3e", "google", "starwars"
}

THEMES = {
    "dark": {
        "BG": "#101018", "CARD_BG": "#1a1a28", "FG": "#e8e8f0",
        "FG_DIM": "#7a7a92", "ENTRY_BG": "#242436",
        "ACCENT": "#6c5ce7", "ACCENT2": "#a29bfe",
        "STATUS_BG": "#0a0a12",
        "SNOW": ["#ffffff", "#d8d8f0", "#b8c8ff"],
        "BG_WORD": "#1a1a28",
        "CARD_BORDER": "#3a2d7a",
    },
    "light": {
        "BG": "#f4f5fa", "CARD_BG": "#ffffff", "FG": "#1a1a2e",
        "FG_DIM": "#6a6a80", "ENTRY_BG": "#eef0f8",
        "ACCENT": "#6c5ce7", "ACCENT2": "#8b7cf0",
        "STATUS_BG": "#e0e2ee",
        "SNOW": ["#ffffff", "#c8d0f0", "#a8b8ff"],
        "BG_WORD": "#e8eaf4",
        "CARD_BORDER": "#c8b8f0",
    },
}

CUR = dict(THEMES["dark"])
BG = CUR["BG"]; CARD_BG = CUR["CARD_BG"]; FG = CUR["FG"]
FG_DIM = CUR["FG_DIM"]; ENTRY_BG = CUR["ENTRY_BG"]
ACCENT = CUR["ACCENT"]; ACCENT2 = CUR["ACCENT2"]; STATUS_BG = CUR["STATUS_BG"]
CARD_BORDER = CUR["CARD_BORDER"]

BTN_BLUE = "#3b6fd4"; BTN_GREEN = "#2e9e5b"; BTN_PURPLE = "#7d4bb5"
BTN_RED = "#b5443b"; BTN_GREY = "#3a3a4e"

BG_WORDS = ["password", "ПАРОЛЬ", "qwerty", "123456", "admin",
            "secret", "letmein", "hello", "pass", "1234"]

# ---------- НАСТРОЙКИ ----------
def load_settings():
    if os.path.exists(SETTINGS_FILE):
        try:
            with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception: pass
    return {}

def save_settings(data):
    try:
        with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception: pass

# ---------- ЛОГИКА ----------
def check_password_strength(password):
    length = len(password); score = 0; suggestions = []
    if length >= 12: score += 2
    elif length >= 8: score += 1
    else: suggestions.append("Увеличьте длину пароля до 8–12+ символов.")

    has_lower = bool(re.search(r'[a-z]', password))
    has_upper = bool(re.search(r'[A-Z]', password))
    has_digit = bool(re.search(r'\d', password))
    has_symbol = bool(re.search(r'[^a-zA-Z0-9]', password))
    score += sum([has_lower, has_upper, has_digit, has_symbol])

    if not has_lower: suggestions.append("Добавьте строчные буквы (a-z).")
    if not has_upper: suggestions.append("Добавьте заглавные буквы (A-Z).")
    if not has_digit: suggestions.append("Добавьте цифры (0-9).")
    if not has_symbol: suggestions.append("Добавьте спецсимволы (!@#$%^&*).")

    if password.lower() in COMMON_PASSWORDS:
        score = 0
        suggestions.append("Пароль есть в списке частых. Смените его!")

    if re.search(r'(.)\1{2,}', password):
        score -= 1
        suggestions.append("Уберите повторы символов ('aaa', '111').")

    sequences = ['1234','2345','3456','4567','5678','6789',
                 'abcd','bcde','cdef','qwer','wert','erty','asdf']
    if any(s in password.lower() for s in sequences):
        score -= 1
        suggestions.append("Уберите простые последовательности ('1234', 'qwerty').")

    alphabet = 0
    if has_lower: alphabet += 26
    if has_upper: alphabet += 26
    if has_digit: alphabet += 10
    if has_symbol: alphabet += 33
    entropy = round(length * math.log2(alphabet), 1) if alphabet else 0
    score = max(0, min(score, 6))

    if score <= 1: rating = "Очень слабый"
    elif score == 2: rating = "Слабый"
    elif score == 3: rating = "Средний"
    elif score == 4: rating = "Сильный"
    else: rating = "Очень сильный"
    return rating, score, entropy, suggestions

def estimate_crack_time(entropy):
    if entropy <= 0: return "мгновенно"
    seconds = (2 ** (entropy - 1)) / 1e9
    if seconds < 1: return "мгновенно"
    if seconds < 60: return f"{int(seconds)} сек."
    if seconds < 3600: return f"{int(seconds / 60)} мин."
    if seconds < 86400: return f"{int(seconds / 3600)} ч."
    days = seconds / 86400
    if days < 365: return f"{int(days)} дн."
    years = days / 365
    if years < 1e6: return f"{int(years)} лет"
    if years < 1e9: return f"{int(years / 1e6)} млн лет"
    return "миллиарды лет"

def generate_password(length=16):
    alphabet = string.ascii_letters + string.digits + "!@#$%^&*()-_=+"
    while True:
        pwd = ''.join(random.choice(alphabet) for _ in range(length))
        _, score, _, _ = check_password_strength(pwd)
        if score >= 5: return pwd

def save_password(password, label):
    rating, score, entropy, _ = check_password_strength(password)
    date = datetime.now().strftime("%Y-%m-%d %H:%M")
    if not label.strip(): label = "(без названия)"
    line = f"{date} | {label} | {rating} ({score}/6, {entropy} бит) | {password}\n"
    with open(SAVE_FILE, "a", encoding="utf-8") as f: f.write(line)

def load_passwords():
    if not os.path.exists(SAVE_FILE): return []
    with open(SAVE_FILE, "r", encoding="utf-8") as f:
        return [line.rstrip("\n") for line in f if line.strip()]

def clear_saved_file():
    if os.path.exists(SAVE_FILE):
        open(SAVE_FILE, "w", encoding="utf-8").close()

def blend(c1, c2, t):
    c1 = c1.lstrip("#"); c2 = c2.lstrip("#")
    r1 = int(c1[0:2], 16); g1 = int(c1[2:4], 16); b1 = int(c1[4:6], 16)
    r2 = int(c2[0:2], 16); g2 = int(c2[2:4], 16); b2 = int(c2[4:6], 16)
    r = int(r1 + (r2 - r1) * t); g = int(g1 + (g2 - g1) * t); b = int(b1 + (b2 - b1) * t)
    return f"#{r:02x}{g:02x}{b:02x}"

# ---------- КНОПКА ----------
class RoundButton(tk.Canvas):
    def __init__(self, parent, text, command, color, width=150, height=52,
                 radius=14, font=("Segoe UI", 10, "bold"), fg="white",
                 parent_bg=None, icon=""):
        if parent_bg is None: parent_bg = BG
        super().__init__(parent, width=width, height=height + 3,
                         bg=parent_bg, highlightthickness=0, bd=0)
        self.command = command; self.color = color; self.radius = radius
        self.text = text; self.icon = icon; self.font = font; self.fg = fg
        self.w = width; self.h = height
        self._pressed = False; self._hover = False; self._scale = 1.0
        self._draw(color)
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<ButtonPress-1>", self._on_press)
        self.bind("<ButtonRelease-1>", self._on_release)

    def _round_rect(self, x1, y1, x2, y2, r, **kw):
        points = [
            x1+r, y1, x1+r, y1, x2-r, y1, x2-r, y1,
            x2, y1, x2, y1+r, x2, y1+r, x2, y2-r,
            x2, y2-r, x2, y2, x2-r, y2, x2-r, y2,
            x1+r, y2, x1+r, y2, x1, y2, x1, y2-r,
            x1, y2-r, x1, y1+r, x1, y1+r, x1, y1
        ]
        return self.create_polygon(points, smooth=True, **kw)

    def _draw(self, fill, scale=1.0):
        self.delete("all")
        self._round_rect(3, 4, self.w - 1, self.h + 1, self.radius,
                         fill="#0a0a14" if CUR is THEMES["dark"] else "#c8cbe0",
                         outline="")
        w = self.w * scale; h = self.h * scale
        ox = (self.w - w) / 2; oy = (self.h - h) / 2
        self._round_rect(ox, oy, ox + w - 1, oy + h - 1, self.radius,
                         fill=fill, outline="")
        label = f"{self.icon}  {self.text}" if self.icon else self.text
        self.create_text(self.w/2, self.h/2, text=label, fill=self.fg, font=self.font)

    def _shade(self, hex_color, factor):
        hex_color = hex_color.lstrip("#")
        r = int(hex_color[0:2], 16); g = int(hex_color[2:4], 16); b = int(hex_color[4:6], 16)
        r = max(0, min(255, int(r * factor)))
        g = max(0, min(255, int(g * factor)))
        b = max(0, min(255, int(b * factor)))
        return f"#{r:02x}{g:02x}{b:02x}"

    def _on_enter(self, e):
        self._hover = True
        self._draw(self._shade(self.color, 1.15))

    def _on_leave(self, e):
        self._hover = False; self._pressed = False
        self._draw(self.color)

    def _on_press(self, e):
        self._pressed = True
        self._animate_scale(0.94, self._shade(self.color, 0.8))

    def _on_release(self, e):
        if self._pressed and self._hover:
            self._animate_scale(1.0, self._shade(self.color, 1.15))
            play_sound("click")
            if self.command:
                try: self.command()
                except Exception as ex: print("Ошибка кнопки:", ex)
        else:
            self._draw(self.color)
        self._pressed = False

    def _animate_scale(self, target, color):
        mid = (self._scale + target) / 2
        self._draw(color, mid)
        self.after(30, lambda: self._draw(color, target))
        self._scale = target

# ---------- ПОЛЕ ВВОДА ----------
class RoundEntry(tk.Frame):
    def __init__(self, parent, width=560, height=52, radius=12,
                 icon="", placeholder="", show="", has_eye=False,
                 bg_parent=None, font=("Consolas", 12)):
        if bg_parent is None: bg_parent = CARD_BG
        super().__init__(parent, bg=bg_parent)
        self.icon = icon; self.placeholder = placeholder
        self._has_placeholder = False; self._show_char = show
        self._eye_visible = False; self.has_eye = has_eye

        self.frame = tk.Frame(self, bg=ENTRY_BG, highlightthickness=1,
                              highlightbackground="#2e2e44",
                              highlightcolor=ACCENT2)
        self.frame.pack(fill="x")

        if icon:
            self.icon_label = tk.Label(self.frame, text=icon, bg=ENTRY_BG,
                                       fg=ACCENT2, font=("Segoe UI", 12))
            self.icon_label.pack(side="left", padx=(10, 4))

        if has_eye:
            self.eye_label = tk.Label(self.frame, text="👁", bg=ENTRY_BG,
                                       fg=FG_DIM, font=("Segoe UI", 14),
                                       cursor="hand2")
            self.eye_label.pack(side="right", padx=(4, 10))
            self.eye_label.bind("<Button-1>", self._toggle_eye)

        self.entry = tk.Entry(self.frame, font=font, bg=ENTRY_BG, fg=FG,
                              insertbackground=FG, relief="flat", bd=0,
                              highlightthickness=0, show=show)
        self.entry.pack(side="left", fill="both", expand=True,
                        ipady=8, padx=(0 if icon else 10, 0))

        self.entry.bind("<FocusIn>", self._on_focus_in)
        self.entry.bind("<FocusOut>", self._on_focus_out)

        if placeholder:
            self._set_placeholder(placeholder)
            self.entry.bind("<FocusIn>", self._clear_placeholder_on_focus, add="+")
            self.entry.bind("<FocusOut>", self._restore_placeholder_on_blur, add="+")

    def _toggle_eye(self, e=None):
        self._eye_visible = not self._eye_visible
        self.entry.config(show="" if self._eye_visible else self._show_char)
        self.eye_label.config(text="🙈" if self._eye_visible else "👁")
        self.entry.focus_set()

    def _on_focus_in(self, e):
        self.frame.config(highlightbackground=ACCENT2, highlightcolor=ACCENT2)

    def _on_focus_out(self, e):
        self.frame.config(highlightbackground="#2e2e44", highlightcolor="#2e2e44")

    def _set_placeholder(self, text):
        self.entry.insert(0, text); self.entry.config(fg=FG_DIM)
        self._has_placeholder = True

    def _clear_placeholder_on_focus(self, e):
        if self._has_placeholder:
            self.entry.delete(0, tk.END); self.entry.config(fg=FG)
            self._has_placeholder = False

    def _restore_placeholder_on_blur(self, e):
        if not self.entry.get(): self._set_placeholder(self.placeholder)

    def get(self):
        if self._has_placeholder: return ""
        return self.entry.get()

    def set(self, value):
        self.entry.delete(0, tk.END); self.entry.insert(0, value)
        self.entry.config(fg=FG); self._has_placeholder = False

    def delete(self, *args): self.entry.delete(*args)
    def insert(self, index, value):
        self.entry.insert(index, value); self.entry.config(fg=FG)
        self._has_placeholder = False
    def bind_key(self, cb): self.entry.bind("<KeyRelease>", cb)
    def bind_enter(self, cb): self.entry.bind("<Return>", cb)
    def focus(self): self.entry.focus_set()

# ---------- ФОН ----------
class Background:
    def __init__(self, root, w=700, h=860, count=150):
        try:
            self.root = root; self.w = w; self.h = h
            self.canvas = tk.Canvas(root, width=w, height=h, bg=BG,
                                    highlightthickness=0, bd=0)
            self.canvas.place(x=0, y=0)

            self.grad_color1 = "#0a0a14"
            self.grad_color2 = "#151528"
            self.grad_phase = 0
            self._draw_bg_gradient()

            self.words = []; self.flakes = []; self._tick = 0
            self._snow_multiplier = 1
            self._draw_bg_words(); self._draw_small_tree()
            for _ in range(count): self._make_flake()
            self._animate()
        except Exception as e:
            print("Фон не запустился:", e)

    def _draw_bg_gradient(self):
        c = self.canvas
        c.delete("grad")
        for i in range(self.h):
            t = i / max(self.h - 1, 1)
            color = blend(self.grad_color1, self.grad_color2, t)
            c.create_line(0, i, self.w, i, fill=color, tags="grad")
        c.tag_lower("grad")

    def _animate_gradient(self):
        try:
            self.grad_phase += 1
            cycle = self.grad_phase % 200
            if cycle < 100:
                t = cycle / 100
                c1 = blend("#0a0a14", "#14142e", t)
                c2 = blend("#151528", "#0a0a1e", t)
            else:
                t = (cycle - 100) / 100
                c1 = blend("#14142e", "#0a0a14", t)
                c2 = blend("#0a0a1e", "#151528", t)
            self.grad_color1 = c1
            self.grad_color2 = c2
            self._draw_bg_gradient()
        except Exception: pass

    def _draw_bg_words(self):
        random.seed(42)
        for i in range(10):
            text = BG_WORDS[i % len(BG_WORDS)]
            x = random.randint(20, self.w - 20); y = random.randint(20, self.h - 20)
            angle = random.choice([-45, -30, 15, 30, 45])
            speed = random.uniform(0.04, 0.1)
            item = self.canvas.create_text(x, y, text=text, fill=CUR["BG_WORD"],
                                           font=("Consolas", random.choice([14, 18, 22]), "bold"),
                                           angle=angle)
            self.words.append({"item": item, "x": x, "y": y, "speed": speed})
        random.seed()

    def _draw_small_tree(self):
        c = self.canvas; x = 50; base_y = self.h - 30
        c.create_oval(x - 22, base_y - 3, x + 22, base_y + 6,
                      fill="#0a0a14", outline="", tags="tree")
        c.create_rectangle(x - 3, base_y - 18, x + 3, base_y,
                           fill="#5a3418", outline="", tags="tree")
        for ty, half_w, height in [(base_y - 16, 26, 24), (base_y - 38, 20, 22), (base_y - 58, 14, 20)]:
            c.create_polygon(x - half_w, ty, x + half_w, ty, x, ty - height,
                             fill="#1b7a3e", outline="#0e4a24", width=1, tags="tree")
            c.create_polygon(x - half_w + 3, ty - 1, x + half_w - 3, ty - 1,
                             x, ty - height + 3, fill="#2ea35a", outline="", tags="tree")
            for i in range(5):
                t = i / 4; px = x - half_w + (half_w * 2) * t
                curve = 1 - abs(t - 0.5) * 1.4
                r = 2 + curve * 2
                c.create_oval(px - r, ty - r - 1, px + r, ty + r - 1,
                              fill="#ffffff", outline="", tags="tree")
        c.create_text(x, base_y - 82, text="★", fill="#ffd54a",
                      font=("Segoe UI", 10, "bold"), tags="tree")

    def _make_flake(self):
        size = random.choice([1, 1, 2, 2]); x = random.randint(0, self.w)
        y = random.randint(-self.h, self.h)
        speed = random.uniform(0.3, 0.9) * self._snow_multiplier
        drift = random.uniform(-0.25, 0.25); base = random.choice(CUR["SNOW"])
        if random.random() < 0.2:
            item = self.canvas.create_text(x, y, text="❄", fill=base,
                                           font=("Segoe UI", random.choice([6, 7])))
            is_star = True
        else:
            item = self.canvas.create_oval(x, y, x + size, y + size, fill=base, outline="")
            is_star = False
        self.flakes.append({"item": item, "x": x, "y": y, "size": size,
                            "speed": speed, "drift": drift, "is_star": is_star})

    def easter_snow(self):
        self._snow_multiplier = 3
        for _ in range(200): self._make_flake()
        self.root.after(5000, self._reset_snow)

    def _reset_snow(self): self._snow_multiplier = 1

    def _animate(self):
        try:
            self._tick += 1
            if self._tick % 60 == 0:
                self._animate_gradient()
            for w in self.words:
                w["y"] += w["speed"]
                if w["y"] > self.h + 30: w["y"] = -30
                self.canvas.coords(w["item"], w["x"], w["y"])
            for f in self.flakes:
                f["y"] += f["speed"]; f["x"] += f["drift"]
                if f["y"] > self.h:
                    f["y"] = random.randint(-40, -5); f["x"] = random.randint(0, self.w)
                if f["x"] < 0: f["x"] = self.w
                elif f["x"] > self.w: f["x"] = 0
                if f["is_star"]: self.canvas.coords(f["item"], f["x"], f["y"])
                else: self.canvas.coords(f["item"], f["x"], f["y"],
                                         f["x"] + f["size"], f["y"] + f["size"])
            self.root.after(33, self._animate)
        except Exception: pass

# ---------- ДИАЛОГИ ----------
class DarkDialog(tk.Toplevel):
    def __init__(self, parent, title, message, kind="info"):
        super().__init__(parent)
        self.title(title); self.configure(bg=CUR["CARD_BG"])
        self.resizable(False, False); self.transient(parent); self.grab_set()
        w, h = 460, 240
        px = parent.winfo_rootx() + parent.winfo_width() // 2 - w // 2
        py = parent.winfo_rooty() + parent.winfo_height() // 2 - h // 2
        self.geometry(f"{w}x{h}+{px}+{py}")
        colors = {"info": BTN_BLUE, "warn": "#e67e22", "error": BTN_RED, "ok": BTN_GREEN}
        icons = {"info": "ℹ", "warn": "⚠", "error": "✖", "ok": "✔"}
        color = colors.get(kind, BTN_BLUE); icon = icons.get(kind, "ℹ")
        tk.Label(self, text=icon, font=("Segoe UI", 26, "bold"),
                 bg=CUR["CARD_BG"], fg=color).pack(pady=(18, 4))
        tk.Label(self, text=title, font=("Segoe UI", 13, "bold"),
                 bg=CUR["CARD_BG"], fg=CUR["FG"]).pack()
        tk.Label(self, text=message, font=("Segoe UI", 10),
                 bg=CUR["CARD_BG"], fg=CUR["FG_DIM"],
                 wraplength=420, justify="center").pack(pady=(8, 12), padx=20)
        RoundButton(self, "OK", self.destroy, color, width=120, height=40,
                    parent_bg=CUR["CARD_BG"]).pack(pady=8)
        if kind == "ok": play_sound("ok")
        elif kind == "error": play_sound("error")
    def wait(self): self.wait_window(self)

def show_dialog(parent, title, message, kind="info"):
    d = DarkDialog(parent, title, message, kind); d.wait()

def ask_yes_no(parent, title, message):
    result = {"value": False}
    win = tk.Toplevel(parent); win.title(title)
    win.configure(bg=CUR["CARD_BG"]); win.resizable(False, False)
    win.transient(parent); win.grab_set()
    w, h = 440, 200
    px = parent.winfo_rootx() + parent.winfo_width() // 2 - w // 2
    py = parent.winfo_rooty() + parent.winfo_height() // 2 - h // 2
    win.geometry(f"{w}x{h}+{px}+{py}")
    tk.Label(win, text=title, font=("Segoe UI", 13, "bold"),
             bg=CUR["CARD_BG"], fg=CUR["FG"]).pack(pady=(20, 6))
    tk.Label(win, text=message, font=("Segoe UI", 10),
             bg=CUR["CARD_BG"], fg=CUR["FG_DIM"],
             wraplength=400, justify="center").pack(padx=20)
    row = tk.Frame(win, bg=CUR["CARD_BG"]); row.pack(pady=18)
    def yes(): result["value"] = True; win.destroy()
    def no(): result["value"] = False; win.destroy()
    RoundButton(row, "Да", yes, BTN_GREEN, width=120, height=40,
                parent_bg=CUR["CARD_BG"]).pack(side="left", padx=6)
    RoundButton(row, "Нет", no, BTN_GREY, width=120, height=40,
                parent_bg=CUR["CARD_BG"]).pack(side="left", padx=6)
    win.wait_window(win)
    return result["value"]

# ---------- МЕНЮ ----------
class DropdownMenu(tk.Toplevel):
    def __init__(self, parent, items):
        super().__init__(parent)
        self.overrideredirect(True); self.configure(bg=CUR["CARD_BG"])
        self.attributes("-topmost", True)
        frame = tk.Frame(self, bg=CUR["CARD_BG"], padx=4, pady=4); frame.pack()
        for text, cmd in items:
            btn = tk.Label(frame, text=text, font=("Segoe UI", 10),
                           bg=CUR["CARD_BG"], fg=CUR["FG"],
                           anchor="w", padx=12, pady=8, cursor="hand2")
            btn.pack(fill="x")
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg=CUR["ENTRY_BG"]))
            btn.bind("<Leave>", lambda e, b=btn: b.config(bg=CUR["CARD_BG"]))
            btn.bind("<Button-1>", lambda e, c=cmd: self._run(c))
        self.bind("<FocusOut>", lambda e: self.destroy()); self.focus_set()
    def _run(self, cmd):
        self.destroy()
        try: cmd()
        except Exception as ex: print("Ошибка меню:", ex)

# ---------- ПРИЛОЖЕНИЕ ----------
class PasswordApp:
    def __init__(self, root):
        self.root = root
        self.settings = load_settings()
        self.auto_clear_clip = self.settings.get("auto_clear_clip", True)
        self.theme_name = self.settings.get("theme", "dark")
        self._apply_theme(self.theme_name)
        root.title("Проверка надёжности пароля")
        root.geometry("700x860")
        root.resizable(False, False)
        root.configure(bg=BG)
        self._set_icon()
        self._animate_window_open()
        self.clip_timer = None
        self.stats = {"checked": 0, "saved": 0, "generated": 0}
        self._last_rating = None
        self._meter_current = 0
        self._meter_target = 0
        self.bg_layer = Background(root, w=700, h=860, count=150)
        self._build_ui()
        self.root.after(300, self.entry.focus)
        self.entry.bind_enter(lambda e: self.show_recommendations())

    def _set_icon(self):
        try:
            icon = tk.PhotoImage(width=32, height=32)
            for y in range(32):
                for x in range(32):
                    if (x - 16)**2 + (y - 16)**2 < 14**2: icon.put("#6c5ce7", (x, y))
            self.root.iconphoto(True, icon)
        except Exception: pass

    def _animate_window_open(self):
        self.root.attributes("-alpha", 0.0)
        def step(a=0.0):
            a += 0.1
            if a >= 1.0:
                self.root.attributes("-alpha", 1.0); return
            self.root.attributes("-alpha", a)
            self.root.after(20, lambda: step(a))
        step()

    def _apply_theme(self, name):
        global BG, CARD_BG, FG, FG_DIM, ENTRY_BG, ACCENT, ACCENT2, STATUS_BG, CARD_BORDER
        CUR.update(THEMES[name])
        BG = CUR["BG"]; CARD_BG = CUR["CARD_BG"]; FG = CUR["FG"]
        FG_DIM = CUR["FG_DIM"]; ENTRY_BG = CUR["ENTRY_BG"]
        ACCENT = CUR["ACCENT"]; ACCENT2 = CUR["ACCENT2"]; STATUS_BG = CUR["STATUS_BG"]
        CARD_BORDER = CUR["CARD_BORDER"]

    def _toggle_theme(self):
        self.theme_name = "light" if self.theme_name == "dark" else "dark"
        self.settings["theme"] = self.theme_name; save_settings(self.settings)
        self._apply_theme(self.theme_name)
        self.root.destroy()
        new_root = tk.Tk(); PasswordApp(new_root); new_root.mainloop()

    def _build_ui(self):
        header = tk.Frame(self.root, bg=BG); header.pack(fill="x")
        self.header_canvas = tk.Canvas(header, width=700, height=90,
                                       highlightthickness=0, bd=0, bg=BG)
        self.header_canvas.pack()
        for i in range(90):
            t = i / 89
            r = int(20 + (45 - 20) * t); g = int(20 + (25 - 20) * t); b = int(36 + (75 - 36) * t)
            self.header_canvas.create_line(0, i, 700, i, fill=f"#{r:02x}{g:02x}{b:02x}")
        self.header_canvas.create_text(350, 38, text="Проверка надёжности пароля",
                                       fill="#e8e8f0", font=("Segoe UI", 18, "bold"))
        self.header_canvas.create_text(350, 66, text="Оцените стойкость пароля за секунду",
                                       fill="#9a9ab0", font=("Segoe UI", 9))
        theme_btn = tk.Button(header, text="☀" if self.theme_name == "dark" else "☾",
                              command=self._toggle_theme, font=("Segoe UI", 13),
                              bg="#1a1a28", fg="white", relief="flat", bd=0,
                              activebackground="#2a2a3e", activeforeground="white",
                              cursor="hand2")
        theme_btn.place(x=650, y=12, width=34, height=30)

        btn_card = tk.Frame(self.root, bg=BG); btn_card.pack(pady=(16, 10))
        RoundButton(btn_card, "Проверить", self.show_recommendations,
                    BTN_BLUE, width=180, height=50, parent_bg=BG, icon="🔍"
                    ).grid(row=0, column=0, padx=5, pady=5)
        RoundButton(btn_card, "Сгенерировать", self.generate,
                    BTN_GREEN, width=180, height=50, parent_bg=BG, icon="🎲"
                    ).grid(row=0, column=1, padx=5, pady=5)
        RoundButton(btn_card, "Сохранить", self.save_current,
                    BTN_GREEN, width=180, height=50, parent_bg=BG, icon="💾"
                    ).grid(row=0, column=2, padx=5, pady=5)

        more_btn = tk.Button(self.root, text="Ещё ⋯", command=self._show_more_menu,
                             font=("Segoe UI", 10), bg=BTN_GREY, fg="white",
                             relief="flat", bd=0, cursor="hand2",
                             activebackground="#4a4a5e", activeforeground="white",
                             width=12, height=2)
        more_btn.pack(pady=(0, 14))

        card_container = tk.Frame(self.root, bg=CARD_BORDER)
        card_container.pack(fill="x", padx=29, pady=(0, 8))
        self.card = tk.Frame(card_container, bg=CARD_BG)
        self.card.pack(fill="x", padx=1, pady=1)

        tk.Label(self.card, text="От чего пароль", font=("Segoe UI", 9),
                 bg=CARD_BG, fg=FG_DIM).pack(anchor="w", padx=18, pady=(16, 4))
        self.label_entry = RoundEntry(self.card, width=580, height=48, radius=12,
                                       icon="🏷", placeholder="Например: ВКонтакте, почта, банк",
                                       bg_parent=CARD_BG, font=("Consolas", 11))
        self.label_entry.pack(padx=18, pady=(0, 10), fill="x")

        tk.Label(self.card, text="Пароль", font=("Segoe UI", 9),
                 bg=CARD_BG, fg=FG_DIM).pack(anchor="w", padx=18, pady=(0, 4))
        self.entry = RoundEntry(self.card, width=580, height=48, radius=12,
                                 icon="🔒", placeholder="Введите пароль",
                                 show="•", has_eye=True,
                                 bg_parent=CARD_BG, font=("Consolas", 12))
        self.entry.pack(padx=18, pady=(0, 4), fill="x")
        self.entry.bind_key(lambda e: self.update_meter())

        self.hint_label = tk.Label(self.card, text="", font=("Segoe UI", 9),
                                    bg=CARD_BG, fg=FG_DIM, anchor="w")
        self.hint_label.pack(fill="x", padx=18, pady=(0, 8))

        tk.Label(self.card, text="Надёжность", font=("Segoe UI", 9),
                 bg=CARD_BG, fg=FG_DIM).pack(anchor="w", padx=18, pady=(0, 6))
        self.meter_canvas = tk.Canvas(self.card, width=580, height=22,
                                       bg=CARD_BG, highlightthickness=0, bd=0)
        self.meter_canvas.pack(padx=18)

        self.info_label = tk.Label(self.card, text="—", font=("Segoe UI", 11),
                                    bg=CARD_BG, fg=FG_DIM)
        self.info_label.pack(pady=(8, 16))
        self._draw_meter(0)

        self.status = tk.Label(self.root, text=f"Файл: {SAVE_FILE}",
                                font=("Segoe UI", 8), bg=STATUS_BG, fg=FG_DIM,
                                anchor="w", padx=10, wraplength=680, justify="left")
        self.status.pack(side="bottom", fill="x")

    def _show_more_menu(self):
        items = [
            ("Копировать пароль", self.copy_to_clipboard),
            ("Очистить поле", self.clear),
            ("Мои пароли", self.show_saved),
            ("Статистика", self.show_stats),
            ("Демо-режим", self.demo_mode),
            ("Очистить файл", self.clear_saved),
            ("Сменить тему", self._toggle_theme),
        ]
        x = self.root.winfo_rootx() + 350 - 80
        y = self.root.winfo_rooty() + 250
        menu = DropdownMenu(self.root, items)
        menu.geometry(f"+{x}+{y}")

    def _meter_color(self, t):
        if t < 0.5:
            tt = t / 0.5
            r = 231; g = int(76 + 120 * tt); b = int(60 - 60 * tt)
        else:
            tt = (t - 0.5) / 0.5
            r = int(241 - 195 * tt); g = int(196 + 8 * tt); b = int(15 + 98 * tt)
        return f"#{r:02x}{g:02x}{b:02x}"

    def _draw_meter(self, score):
        c = self.meter_canvas; c.delete("all")
        w, h = 580, 22
        c.create_rectangle(0, 0, w, h, fill="#242436", outline="")
        if score <= 0: return
        fill_w = int(w * score / 6)
        for i in range(fill_w):
            t = i / max(fill_w - 1, 1)
            c.create_line(i, 0, i, h, fill=self._meter_color(t))
        if score >= 5:
            for i in range(fill_w):
                c.create_line(i, 0, i, h, fill="#b8a8ff", stipple="gray50")

    def _animate_meter(self):
        try:
            if self._meter_current == self._meter_target: return
            step = 1 if self._meter_target > self._meter_current else -1
            self._meter_current += step
            self._draw_meter(self._meter_current)
            self.root.after(40, self._animate_meter)
        except Exception: pass

    def update_meter(self):
        pwd = self.entry.get()
        if pwd.strip().lower() == "snow":
            self.bg_layer.easter_snow()
            self.hint_label.config(text="❄ Пасхалка активирована! ❄", fg=ACCENT2)
            return
        if not pwd:
            self._meter_target = 0
            self._animate_meter()
            self.info_label.config(text="—", fg=FG_DIM)
            self.hint_label.config(text="")
            self._last_rating = None
            return
        rating, score, entropy, tips = check_password_strength(pwd)
        self._meter_target = score
        self._animate_meter()
        crack = estimate_crack_time(entropy)
        colors = {"Очень слабый": "#e74c3c", "Слабый": "#e67e22",
                  "Средний": "#f1c40f", "Сильный": "#2ecc71", "Очень сильный": "#16a085"}
        self.info_label.config(text=f"{rating}  ·  {entropy} бит  ·  взлом: {crack}",
                                fg=colors[rating])
        if score <= 2 and tips:
            self.hint_label.config(text="⚠ " + tips[0], fg="#e67e22")
        else:
            self.hint_label.config(text="")
        if rating in ("Очень слабый", "Слабый") and self._last_rating != rating:
            play_sound("weak")
        self._last_rating = rating
        self.status.config(text=f"Баллы: {score}/6 • Энтропия: {entropy} бит")

    def show_recommendations(self):
        pwd = self.entry.get()
        if not pwd:
            show_dialog(self.root, "Внимание", "Сначала введите пароль.", "warn"); return
        rating, score, entropy, tips = check_password_strength(pwd)
        text = f"Оценка: {rating} ({score}/6)\nЭнтропия: {entropy} бит\nВремя взлома: {estimate_crack_time(entropy)}\n\n"
        text += ("Рекомендации:\n• " + "\n• ".join(tips)) if tips else "Пароль выглядит надёжно."
        show_dialog(self.root, "Результат проверки", text, "ok" if not tips else "info")
        self.stats["checked"] += 1

    def generate(self):
        pwd = generate_password(16); self.entry.set(pwd); self.update_meter()
        self.stats["generated"] += 1
        self.status.config(text="Сгенерирован новый пароль")

    def copy_to_clipboard(self):
        pwd = self.entry.get()
        if not pwd:
            show_dialog(self.root, "Внимание", "Нечего копировать.", "warn"); return
        self.root.clipboard_clear(); self.root.clipboard_append(pwd)
        if self.auto_clear_clip:
            self.status.config(text="Скопировано. Буфер очистится через 30 сек.")
            if self.clip_timer: self.root.after_cancel(self.clip_timer)
            self.clip_timer = self.root.after(30000, self._clear_clipboard)
        else: self.status.config(text="Пароль скопирован")

    def _clear_clipboard(self):
        try:
            self.root.clipboard_clear()
            self.status.config(text="Буфер обмена очищен")
        except Exception: pass

    def clear(self):
        self.entry.delete(0, tk.END); self.label_entry.delete(0, tk.END)
        self.update_meter(); self.status.config(text="Поле очищено")

    def save_current(self):
        pwd = self.entry.get()
        if not pwd:
            show_dialog(self.root, "Внимание", "Сначала введите пароль.", "warn"); return
        label = self.label_entry.get().strip()
        if not label:
            if not ask_yes_no(self.root, "Нет названия",
                              "Поле «От чего пароль» пустое.\nСохранить без названия?"): return
        try:
            save_password(pwd, label); play_sound("ok"); self.stats["saved"] += 1
        except Exception as e:
            show_dialog(self.root, "Ошибка сохранения",
                        f"Не удалось записать файл:\n{e}", "error"); return
        rating, score, entropy, _ = check_password_strength(pwd)
        name = label if label else "(без названия)"
        self.status.config(text=f"Сохранено: {name} | {rating} ({score}/6)")
        show_dialog(self.root, "Сохранено",
                    f"Пароль для «{name}» сохранён.\n\nФайл:\n{SAVE_FILE}", "ok")

    def show_saved(self):
        lines = load_passwords()
        if not lines:
            show_dialog(self.root, "Мои пароли",
                        f"Пока ничего не сохранено.\n\nФайл:\n{SAVE_FILE}"); return
        win = tk.Toplevel(self.root); win.title("Мои сохранённые пароли")
        win.geometry("760x460"); win.configure(bg=BG); win.transient(self.root)
        tk.Label(win, text=f"Сохранённые пароли ({len(lines)})",
                 font=("Segoe UI", 14, "bold"), bg=BG, fg=FG).pack(pady=(12, 6))
        frame = tk.Frame(win, bg=CARD_BG); frame.pack(fill="both", expand=True, padx=18, pady=6)
        scroll = tk.Scrollbar(frame); scroll.pack(side="right", fill="y")
        text = tk.Text(frame, font=("Consolas", 10), bg=ENTRY_BG, fg=FG,
                       insertbackground=FG, relief="flat", bd=0,
                       yscrollcommand=scroll.set, wrap="word", padx=8, pady=8)
        text.pack(side="left", fill="both", expand=True); scroll.config(command=text.yview)
        for line in lines: text.insert("end", line + "\n\n")
        text.config(state="disabled")
        RoundButton(win, "Закрыть", win.destroy, BTN_GREY,
                    width=140, height=42, parent_bg=BG).pack(pady=10)

    def show_stats(self):
        lines = load_passwords()
        text = (f"Проверок за сессию: {self.stats['checked']}\n"
                f"Сгенерировано: {self.stats['generated']}\n"
                f"Сохранено: {self.stats['saved']}\n"
                f"Всего в файле: {len(lines)}\n\n"
                f"Тема: {'тёмная' if self.theme_name == 'dark' else 'светлая'}")
        show_dialog(self.root, "Статистика", text, "info")

    def clear_saved(self):
        if not os.path.exists(SAVE_FILE):
            show_dialog(self.root, "Мои пароли", "Файл ещё не создан."); return
        if ask_yes_no(self.root, "Подтверждение",
                      f"Удалить все пароли из файла?\n\n{SAVE_FILE}"):
            clear_saved_file(); self.status.config(text="Файл с паролями очищен")

    def demo_mode(self):
        examples = ["12345", "password", "qwerty123", "Hello123", "Tr0ub4dor&3", "Xk#9mQ2!vL7@pR4"]
        lines = []
        for pwd in examples:
            rating, score, entropy, _ = check_password_strength(pwd)
            lines.append(f"{pwd:25} → {rating:15} ({score}/6, {entropy} бит)")
        text = "Демонстрация работы программы:\n\n" + "\n".join(lines)
        show_dialog(self.root, "Демо-режим", text, "info")

# ---------- МАСТЕР-ПАРОЛЬ ----------
def ask_master_password(root):
    if not os.path.exists(MP_FILE):
        d = tk.Toplevel(root); d.title("Мастер-пароль"); d.configure(bg=CUR["CARD_BG"])
        d.geometry("380x220"); d.resizable(False, False)
        tk.Label(d, text="Придумайте мастер-пароль", font=("Segoe UI", 12, "bold"),
                 bg=CUR["CARD_BG"], fg=CUR["FG"]).pack(pady=(20, 6))
        tk.Label(d, text="Он будет запрашиваться при каждом запуске",
                 font=("Segoe UI", 9), bg=CUR["CARD_BG"], fg=CUR["FG_DIM"]).pack()
        entry = tk.Entry(d, show="•", font=("Consolas", 12), bg=ENTRY_BG, fg=FG,
                         insertbackground=FG, relief="flat", bd=0, highlightthickness=1,
                         highlightbackground="#2e2e44", highlightcolor=ACCENT2)
        entry.pack(padx=30, pady=10, fill="x", ipady=4); entry.focus_set()
        result = {"pwd": None}
        def ok():
            p = entry.get()
            if len(p) < 4: return
            result["pwd"] = p; d.destroy()
        RoundButton(d, "Готово", ok, BTN_GREEN, width=140, height=40,
                    parent_bg=CUR["CARD_BG"]).pack(pady=8)
        d.wait_window(d)
        if result["pwd"]:
            h = hashlib.sha256(result["pwd"].encode()).hexdigest()
            with open(MP_FILE, "w", encoding="utf-8") as f: f.write(h)
        return True
    with open(MP_FILE, "r", encoding="utf-8") as f: saved_hash = f.read().strip()
    d = tk.Toplevel(root); d.title("Вход"); d.configure(bg=CUR["CARD_BG"])
    d.geometry("380x200"); d.resizable(False, False); d.grab_set()
    tk.Label(d, text="Введите мастер-пароль", font=("Segoe UI", 12, "bold"),
             bg=CUR["CARD_BG"], fg=CUR["FG"]).pack(pady=(20, 6))
    entry = tk.Entry(d, show="•", font=("Consolas", 12), bg=ENTRY_BG, fg=FG,
                     insertbackground=FG, relief="flat", bd=0, highlightthickness=1,
                     highlightbackground="#2e2e44", highlightcolor=ACCENT2)
    entry.pack(padx=30, pady=10, fill="x", ipady=4); entry.focus_set()
    result = {"ok": False}
    def check():
        h = hashlib.sha256(entry.get().encode()).hexdigest()
        if h == saved_hash: result["ok"] = True; d.destroy()
        else: entry.delete(0, tk.END); d.bell()
    RoundButton(d, "Войти", check, BTN_GREEN, width=140, height=40,
                parent_bg=CUR["CARD_BG"]).pack(pady=8)
    d.wait_window(d)
    return result["ok"]

# ---------- ЗАПУСК ----------
if __name__ == "__main__":
    root = tk.Tk(); root.withdraw()
    if not ask_master_password(root):
        root.destroy(); sys.exit(0)
    root.deiconify()
    app = PasswordApp(root)
    root.mainloop()