"""
╔══════════════════════════════════════════════════════════╗
║        ROBLOX MACRO TOOL v5.0                            ║
║   AFK · Macro · Discord · Dual Theme · Kemono Edition    ║
║                                                          ║
║  by rezkiplay                                            ║
║  GitHub  : github.com/rezkiplay                         ║
╚══════════════════════════════════════════════════════════╝
Requirements:
    pip install pyautogui keyboard pynput requests
Run:
    python roblox_macro_tool.py
Hotkey Default:
    [K] Toggle AFK   [X] Toggle Macro   [Q] Stop Semua   [C] Toggle Record
"""

import tkinter as tk
import tkinter.ttk as ttk
from tkinter import messagebox, scrolledtext
import threading
import time
import json
import os
import sys
import random
import webbrowser
import requests
import pyautogui
import keyboard
from pynput import mouse, keyboard as pynput_kb
from datetime import datetime, timedelta

pyautogui.FAILSAFE = False

# ─────────────────────────────────────────
#  DUAL THEME PALETTES
# ─────────────────────────────────────────
THEMES = {
    "cyber": {
        "BG":      "#080a10", "BG2":    "#0d0f18", "BG3":    "#131620",
        "CARD":    "#171a28", "CARD2":  "#1c2030", "CARD3":  "#20243a",
        "ACCENT":  "#00e5ff", "ACCENT2":"#7c3aed", "ACCENT3":"#ff6b35",
        "GREEN":   "#00ff88", "RED":    "#ff3355", "YELLOW": "#ffcc00",
        "ORANGE":  "#ff8c00", "PINK":   "#ff2d78", "TEAL":   "#00bcd4",
        "TEXT":    "#dde4f0", "SUBTEXT":"#556070",
        "BORDER":  "#1e2235", "BORDER2":"#252a42",
        "NAME":    "Cyber Blue",
        "ICON":    "⚡",
    },
    "kemono": {
        "BG":      "#0e0b14", "BG2":    "#140f1e", "BG3":    "#1a1428",
        "CARD":    "#1e1830", "CARD2":  "#241d3a", "CARD3":  "#2a2242",
        "ACCENT":  "#ff7eb3", "ACCENT2":"#c084fc", "ACCENT3":"#fb923c",
        "GREEN":   "#4ade80", "RED":    "#f87171", "YELLOW": "#fbbf24",
        "ORANGE":  "#fb923c", "PINK":   "#f472b6", "TEAL":   "#2dd4bf",
        "TEXT":    "#f0e6ff", "SUBTEXT":"#7b6fa0",
        "BORDER":  "#2d2550", "BORDER2":"#3d3365",
        "NAME":    "Kemono 🐾",
        "ICON":    "🐾",
    },
}

# Active theme colors (populated on startup)
T = {}

def apply_theme(name):
    global T
    T = THEMES.get(name, THEMES["cyber"]).copy()

# ─────────────────────────────────────────
#  SETTINGS
# ─────────────────────────────────────────
SETTINGS_FILE = "macro_settings.json"
DEFAULT_SETTINGS = {
    "theme":                    "cyber",
    "afk_interval":             5,
    "afk_keys":                 ["a", "d"],
    "afk_hold_time":            0.15,
    "afk_random_delay":         0.5,
    "afk_countdown":            3,
    "afk_minimize":             True,
    "macro_interval":           0.05,
    "macro_repeat":             0,
    "macro_repeat_delay":       1.0,
    "macro_speed_multiplier":   1.0,
    "record_mouse":             True,
    "record_keyboard":          True,
    "webhook_url":              "",
    "webhook_report_interval":  10,
    "webhook_enabled":          False,
    "hotkey_stop":              "q",
    "hotkey_afk":               "k",
    "hotkey_play":              "x",
    "hotkey_record":            "c",
    "auto_stop_minutes":        0,
    "jiggle_radius":            3,
    "jiggle_interval":          30,
    "scheduled_time":           "00:00",
    "scheduled_target":         "afk",
}

def load_settings():
    if os.path.exists(SETTINGS_FILE):
        with open(SETTINGS_FILE, "r") as f:
            return {**DEFAULT_SETTINGS, **json.load(f)}
    return DEFAULT_SETTINGS.copy()

def save_settings(s):
    with open(SETTINGS_FILE, "w") as f:
        json.dump(s, f, indent=2)

# ─────────────────────────────────────────
#  DISCORD REPORTER
# ─────────────────────────────────────────
class DiscordReporter:
    def __init__(self, app):
        self.app = app
        self._stop_evt = threading.Event()
        self.macro_count = 0
        self.afk_count   = 0

    def start(self):
        self._stop_evt.clear()
        threading.Thread(target=self._loop, daemon=True).start()

    def stop(self):            self._stop_evt.set()
    def increment_macro(self): self.macro_count += 1
    def increment_afk(self):   self.afk_count   += 1

    def send_report(self, final=False):
        url = self.app.settings.get("webhook_url", "")
        if not url: return
        now      = datetime.now().strftime("%d/%m/%Y %H:%M:%S")
        interval = self.app.settings.get("webhook_report_interval", 10)
        icon     = T.get("ICON", "⚡")
        title    = f"{icon} Laporan Final" if final else f"{icon} Laporan — {interval} Menit"
        payload  = {"embeds": [{"title": title, "color": 0x00e5ff,
            "fields": [
                {"name": "🎯 Macro", "value": str(self.macro_count), "inline": True},
                {"name": "🤖 AFK",   "value": str(self.afk_count),  "inline": True},
                {"name": "🕐 Waktu", "value": now,                  "inline": False},
            ],
            "footer": {"text": f"Roblox Macro Tool v5.0 · by rezkiplay"}}]}
        try:
            r = requests.post(url, json=payload, timeout=5)
            self.app.log("✅ Discord report terkirim" if r.status_code == 204
                         else f"⚠️  Discord HTTP {r.status_code}")
        except Exception as e:
            self.app.log(f"❌ Discord gagal: {e}")

    def _loop(self):
        while not self._stop_evt.is_set():
            mins = self.app.settings.get("webhook_report_interval", 10)
            self._stop_evt.wait(mins * 60)
            if not self._stop_evt.is_set() and self.app.settings.get("webhook_enabled"):
                self.send_report()
                self.macro_count = 0
                self.afk_count   = 0

# ─────────────────────────────────────────
#  MACRO RECORDER
# ─────────────────────────────────────────
class MacroRecorder:
    def __init__(self):
        self.events  = []
        self._active = False
        self._t0 = 0
        self._ml = None
        self._kl = None

    def start(self, record_mouse=True, record_kb=True):
        self.events  = []
        self._active = True
        self._t0     = time.time()
        if record_mouse:
            self._ml = mouse.Listener(
                on_move=self._mv, on_click=self._cl, on_scroll=self._sc)
            self._ml.start()
        if record_kb:
            self._kl = pynput_kb.Listener(
                on_press=self._kd, on_release=self._ku)
            self._kl.start()

    def stop(self):
        self._active = False
        if self._ml: self._ml.stop(); self._ml = None
        if self._kl: self._kl.stop(); self._kl = None

    def _ts(self): return round(time.time() - self._t0, 4)

    def _mv(self, x, y):
        if self._active: self.events.append({"type":"move","x":x,"y":y,"t":self._ts()})

    def _cl(self, x, y, btn, pressed):
        if self._active:
            self.events.append({"type":"click","x":x,"y":y,
                                 "button":str(btn),"pressed":pressed,"t":self._ts()})

    def _sc(self, x, y, dx, dy):
        if self._active:
            self.events.append({"type":"scroll","x":x,"y":y,"dx":dx,"dy":dy,"t":self._ts()})

    def _kd(self, key):
        if self._active:
            try: k = key.char
            except: k = str(key)
            self.events.append({"type":"keydown","key":k,"t":self._ts()})

    def _ku(self, key):
        if self._active:
            try: k = key.char
            except: k = str(key)
            self.events.append({"type":"keyup","key":k,"t":self._ts()})

    def save(self, path="macro.json"):
        with open(path,"w") as f: json.dump(self.events, f, indent=2)

    def load(self, path="macro.json"):
        if os.path.exists(path):
            with open(path,"r") as f: self.events = json.load(f)
            return True
        return False

    def count(self): return len(self.events)

# ─────────────────────────────────────────
#  MACRO PLAYER
# ─────────────────────────────────────────
SK = {
    "Key.space": pynput_kb.Key.space,   "Key.enter":     pynput_kb.Key.enter,
    "Key.shift": pynput_kb.Key.shift,   "Key.ctrl":      pynput_kb.Key.ctrl,
    "Key.alt":   pynput_kb.Key.alt,     "Key.backspace": pynput_kb.Key.backspace,
    "Key.tab":   pynput_kb.Key.tab,     "Key.esc":       pynput_kb.Key.esc,
}

class MacroPlayer:
    def __init__(self, recorder, settings, on_cycle, on_done):
        self.recorder = recorder
        self.settings = settings
        self.on_cycle = on_cycle
        self.on_done  = on_done
        self._stop    = threading.Event()

    def start(self):
        self._stop.clear()
        threading.Thread(target=self._loop, daemon=True).start()

    def stop(self): self._stop.set()

    def _loop(self):
        repeat       = self.settings.get("macro_repeat", 0)
        repeat_delay = self.settings.get("macro_repeat_delay", 1.0)
        speed        = self.settings.get("macro_interval", 0.05)
        mult         = max(self.settings.get("macro_speed_multiplier", 1.0), 0.01)
        count = 0
        while not self._stop.is_set():
            self._play_once(speed, mult)
            if self._stop.is_set(): break
            count += 1
            self.on_cycle(count)
            if repeat > 0 and count >= repeat: break
            self._stop.wait(repeat_delay)
        self.on_done()

    def _play_once(self, speed, mult):
        if not self.recorder.events: return
        mc = mouse.Controller()
        kc = pynput_kb.Controller()
        prev = 0
        for ev in self.recorder.events:
            if self._stop.is_set(): break
            delay = max(0, (ev["t"] - prev) * speed / 0.05) / mult
            time.sleep(delay)
            prev = ev["t"]
            try:
                t = ev["type"]
                if   t == "move":   mc.position = (ev["x"], ev["y"])
                elif t == "click":
                    btn = mouse.Button.left if "left" in ev["button"] else mouse.Button.right
                    mc.press(btn) if ev["pressed"] else mc.release(btn)
                elif t == "scroll": mc.scroll(ev["dx"], ev["dy"])
                elif t == "keydown": kc.press(SK.get(ev["key"], ev["key"]))
                elif t == "keyup":   kc.release(SK.get(ev["key"], ev["key"]))
            except Exception: pass

# ─────────────────────────────────────────
#  MAIN APP
# ─────────────────────────────────────────
class RobloxMacroApp:
    def __init__(self, root):
        self.root     = root
        self.settings = load_settings()
        apply_theme(self.settings.get("theme", "cyber"))

        self.recorder = MacroRecorder()
        self.reporter = DiscordReporter(self)
        self.player   = None

        self.afk_running       = False
        self.macro_playing     = False
        self.macro_recording   = False
        self.jiggle_running    = False
        self.auto_stop_running = False
        self.scheduler_running = False

        self._afk_stop_evt  = threading.Event()
        self._kc_afk        = pynput_kb.Controller()   # pynput controller untuk AFK

        self._build_ui()
        self._register_hotkeys()

        if self.settings.get("webhook_enabled") and self.settings.get("webhook_url"):
            self.reporter.start()

        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
        self._start_clock()
        self._tick_sess()

        icon = T.get("ICON","⚡")
        name = T.get("NAME","Cyber Blue")
        self.log(f"{icon} Roblox Macro Tool v5.0  [{name}]  siap!")
        sk = self.settings.get("hotkey_stop","q").upper()
        ak = self.settings.get("hotkey_afk", "k").upper()
        pk = self.settings.get("hotkey_play","x").upper()
        rk = self.settings.get("hotkey_record","c").upper()
        self.log(f"⌨️  [{sk}] Stop  [{ak}] AFK  [{pk}] Play  [{rk}] Record")
        afk_min = "minimize + " if self.settings.get("afk_minimize", True) else ""
        cd = self.settings.get("afk_countdown", 3)
        self.log(f"💡 AFK → {afk_min}countdown {cd}s.  Klik Roblox dulu sebelum tekan [{ak}]")

    # ══════════════════════════════════════
    #  BUILD UI
    # ══════════════════════════════════════
    def _build_ui(self):
        icon = T.get("ICON","⚡")
        name = T.get("NAME","Cyber Blue")
        self.root.title(f"{icon} Roblox Macro Tool v5.0 — {name}")
        self.root.geometry("1120x900")
        self.root.minsize(980, 780)
        self.root.configure(bg=T["BG"])

        self._build_header()
        self._build_statusbar()

        main = tk.Frame(self.root, bg=T["BG"])
        main.pack(fill="both", expand=True)

        self.canvas = tk.Canvas(main, bg=T["BG"], highlightthickness=0, bd=0)
        vsb = tk.Scrollbar(main, orient="vertical", command=self.canvas.yview,
                           bg=T["BG2"], troughcolor=T["BG"], width=8, relief="flat")
        self.canvas.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)

        self.sf = tk.Frame(self.canvas, bg=T["BG"])
        self._cw = self.canvas.create_window((0,0), window=self.sf, anchor="nw")
        self.sf.bind("<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>",
            lambda e: self.canvas.itemconfig(self._cw, width=e.width))
        self.canvas.bind_all("<MouseWheel>",
            lambda e: self.canvas.yview_scroll(int(-1*(e.delta/120)), "units"))

        left  = tk.Frame(self.sf, bg=T["BG"])
        right = tk.Frame(self.sf, bg=T["BG"])
        left.pack(side="left",  fill="both", expand=True, padx=(14,7),  pady=14)
        right.pack(side="right", fill="both", expand=True, padx=(7,14), pady=14)

        self._sec_afk(left)
        self._sec_rec(left)
        self._sec_play(left)
        self._sec_config(right)
        self._sec_protools(right)
        self._sec_discord(right)

        self._build_log()

    # ── HEADER ───────────────────────────
    def _build_header(self):
        self._hdr_frame = tk.Frame(self.root, bg=T["BG2"], height=64,
            highlightthickness=1, highlightbackground=T["BORDER2"])
        self._hdr_frame.pack(fill="x")
        self._hdr_frame.pack_propagate(False)

        inner = tk.Frame(self._hdr_frame, bg=T["BG2"])
        inner.pack(fill="both", expand=True, padx=16)

        left = tk.Frame(inner, bg=T["BG2"])
        left.pack(side="left", pady=8)
        icon = T.get("ICON","⚡")
        tk.Label(left, text=icon, font=("Segoe UI Emoji",22),
                 bg=T["BG2"], fg=T["ACCENT"]).pack(side="left", padx=(0,6))
        tf = tk.Frame(left, bg=T["BG2"])
        tf.pack(side="left")
        tk.Label(tf, text="ROBLOX MACRO TOOL",
                 font=("Segoe UI",15,"bold"), bg=T["BG2"], fg=T["TEXT"]).pack(anchor="w")
        name = T.get("NAME","Cyber Blue")
        tk.Label(tf, text=f"v5.0  ·  {name}  ·  by rezkiplay",
                 font=("Segoe UI",8), bg=T["BG2"], fg=T["SUBTEXT"]).pack(anchor="w")

        right = tk.Frame(inner, bg=T["BG2"])
        right.pack(side="right", pady=10)
        self.clock_var = tk.StringVar(value="00:00:00")
        tk.Label(right, textvariable=self.clock_var,
                 font=("Consolas",12,"bold"), bg=T["BG2"], fg=T["ACCENT"]
                 ).pack(side="right", padx=(10,0))
        s = self.settings
        for text, color in [
            (f"[{s.get('hotkey_stop','q').upper()}] STOP",   T["RED"]),
            (f"[{s.get('hotkey_afk','k').upper()}] AFK",     T["GREEN"]),
            (f"[{s.get('hotkey_play','x').upper()}] PLAY",   T["ACCENT2"]),
            (f"[{s.get('hotkey_record','c').upper()}] REC",  T["YELLOW"]),
        ]:
            tk.Label(right, text=text, font=("Consolas",8,"bold"),
                     bg=T["CARD3"], fg=color, padx=7, pady=4
                     ).pack(side="right", padx=(0,4))
        self._hdr_right = right

    def _rebuild_hdr_badges(self):
        for w in list(self._hdr_right.winfo_children())[1:]:
            w.destroy()
        s = self.settings
        for text, color in [
            (f"[{s.get('hotkey_stop','q').upper()}] STOP",  T["RED"]),
            (f"[{s.get('hotkey_afk','k').upper()}] AFK",    T["GREEN"]),
            (f"[{s.get('hotkey_play','x').upper()}] PLAY",  T["ACCENT2"]),
            (f"[{s.get('hotkey_record','c').upper()}] REC", T["YELLOW"]),
        ]:
            tk.Label(self._hdr_right, text=text, font=("Consolas",8,"bold"),
                     bg=T["CARD3"], fg=color, padx=7, pady=4
                     ).pack(side="right", padx=(0,4))

    # ── STATUS BAR ───────────────────────
    def _build_statusbar(self):
        sb = tk.Frame(self.root, bg=T["BG3"], height=30,
                      highlightthickness=1, highlightbackground=T["BORDER"])
        sb.pack(fill="x")
        sb.pack_propagate(False)
        inner = tk.Frame(sb, bg=T["BG3"])
        inner.pack(fill="both", expand=True, padx=16)
        self.dots = {}
        for lbl, key in [("AFK","afk"),("MACRO","mac"),("REC","rec"),
                         ("JIGGLE","jig"),("SCHED","sch")]:
            f = tk.Frame(inner, bg=T["BG3"])
            f.pack(side="left", padx=(0,18))
            d = tk.Label(f, text="●", font=("Segoe UI",9), bg=T["BG3"], fg=T["SUBTEXT"])
            d.pack(side="left")
            tk.Label(f, text=f" {lbl}", font=("Consolas",8),
                     bg=T["BG3"], fg=T["SUBTEXT"]).pack(side="left")
            self.dots[key] = d
        self.session_var = tk.StringVar(value="Session: 00:00:00")
        self._sess_start = time.time()
        tk.Label(inner, textvariable=self.session_var,
                 font=("Consolas",8), bg=T["BG3"], fg=T["SUBTEXT"]).pack(side="right")

    def _tick_sess(self):
        e = int(time.time()-self._sess_start)
        h,r = divmod(e,3600); m,s = divmod(r,60)
        self.session_var.set(f"Session: {h:02d}:{m:02d}:{s:02d}")
        self.root.after(1000, self._tick_sess)

    def _dot(self, key, on, color=None):
        d = self.dots.get(key)
        if d: self.root.after(0, d.configure, {"fg": (color or T["GREEN"]) if on else T["SUBTEXT"]})

    def _start_clock(self):
        def tick():
            self.clock_var.set(datetime.now().strftime("%H:%M:%S"))
            self.root.after(1000, tick)
        tick()

    # ── LOG ──────────────────────────────
    def _build_log(self):
        lf = tk.Frame(self.root, bg=T["BG2"], height=175,
                      highlightthickness=1, highlightbackground=T["BORDER"])
        lf.pack(fill="x", side="bottom")
        lf.pack_propagate(False)
        lh = tk.Frame(lf, bg=T["BG2"])
        lh.pack(fill="x", padx=14, pady=(5,0))
        icon = T.get("ICON","⚡")
        tk.Label(lh, text=f"{icon} ACTIVITY LOG",
                 font=("Segoe UI",11,"bold"), bg=T["BG2"], fg=T["ACCENT"]).pack(side="left")
        self._btn(lh, "Clear", self._clear_log, T["BG3"], 6).pack(side="right")
        self.log_text = scrolledtext.ScrolledText(
            lf, font=("Consolas",9), bg=T["BG"], fg=T["TEXT"],
            insertbackground=T["ACCENT"], relief="flat",
            padx=14, pady=6, state="disabled", highlightthickness=0)
        self.log_text.pack(fill="both", expand=True)
        self.log_text.tag_configure("ok",    foreground=T["GREEN"])
        self.log_text.tag_configure("error", foreground=T["RED"])
        self.log_text.tag_configure("warn",  foreground=T["YELLOW"])
        self.log_text.tag_configure("info",  foreground=T["ACCENT"])
        self.log_text.tag_configure("paw",   foreground=T["PINK"])

    # ══════════════════════════════════════
    #  WIDGET HELPERS
    # ══════════════════════════════════════
    def _paw_deco(self):
        theme = self.settings.get("theme","cyber")
        return random.choice(["🐾","🦊","🌸","✨","🐱","💜"]) if theme=="kemono" else \
               random.choice(["⚡","◈","▸","◆"])

    def _card(self, parent, title, icon="", color=None):
        c = color or T["ACCENT"]
        outer = tk.Frame(parent, bg=T["CARD"],
                         highlightthickness=1, highlightbackground=T["BORDER2"])
        outer.pack(fill="x", pady=(0,12))
        hdr = tk.Frame(outer, bg=T["CARD2"], padx=14, pady=9)
        hdr.pack(fill="x")
        tk.Label(hdr, text=icon, font=("Segoe UI Emoji",13),
                 bg=T["CARD2"], fg=c).pack(side="left")
        tk.Label(hdr, text=f"  {title}", font=("Segoe UI",12,"bold"),
                 bg=T["CARD2"], fg=T["TEXT"]).pack(side="left")
        tk.Label(hdr, text=self._paw_deco(), font=("Segoe UI Emoji",10),
                 bg=T["CARD2"], fg=T["SUBTEXT"]).pack(side="right")
        tk.Frame(outer, bg=c, height=2).pack(fill="x")
        body = tk.Frame(outer, bg=T["CARD"], padx=16, pady=12)
        body.pack(fill="x")
        return body

    def _btn(self, parent, text, cmd, color=None, width=14):
        c  = color or T["ACCENT"]
        _light = (T["GREEN"], T["YELLOW"], T["ORANGE"], T["ACCENT"],
                  T["PINK"], T["TEAL"], "#4ade80","#fbbf24","#2dd4bf",
                  "#ff7eb3","#f472b6","#00ff88","#ffcc00","#00e5ff")
        fg = "#000000" if c in _light else "#ffffff"
        return tk.Button(parent, text=text, command=cmd,
                         font=("Segoe UI",9,"bold"), bg=c, fg=fg,
                         activebackground=c, activeforeground=fg,
                         relief="flat", cursor="hand2", width=width, pady=6)

    def _bigbtn(self, parent, text, cmd, color=None, width=20):
        c = color or T["GREEN"]
        _light = (T["GREEN"], T["YELLOW"], T["ORANGE"], T["ACCENT"],
                  T["PINK"], T["TEAL"], "#4ade80","#fbbf24","#2dd4bf",
                  "#ff7eb3","#f472b6","#00ff88","#ffcc00","#00e5ff")
        fg = "#000000" if c in _light else "#ffffff"
        return tk.Button(parent, text=text, command=cmd,
                         font=("Segoe UI",10,"bold"), bg=c, fg=fg,
                         activebackground=c, activeforeground=fg,
                         relief="flat", cursor="hand2", width=width, pady=9)

    def _field(self, parent, label, var, row, w=14):
        tk.Label(parent, text=label, font=("Segoe UI",9),
                 bg=T["CARD"], fg=T["SUBTEXT"], anchor="w"
                 ).grid(row=row, column=0, sticky="w", pady=3)
        e = tk.Entry(parent, textvariable=var,
                     font=("Consolas",9), bg=T["BG3"], fg=T["TEXT"],
                     insertbackground=T["ACCENT"], relief="flat", width=w,
                     highlightthickness=1, highlightbackground=T["BORDER2"])
        e.grid(row=row, column=1, sticky="w", padx=(8,0), pady=3)
        return e

    def _chk(self, parent, label, var, color=None):
        c = color or T["ACCENT"]
        return tk.Checkbutton(parent, text=label, variable=var,
                              bg=T["CARD"], fg=T["TEXT"], activebackground=T["CARD"],
                              selectcolor=T["BG3"], font=("Segoe UI",9),
                              activeforeground=c)

    def _sep(self, parent):
        tk.Frame(parent, bg=T["BORDER2"], height=1).pack(fill="x", pady=(8,0))
        deco = "· 🐾 ·" if self.settings.get("theme","cyber")=="kemono" else "─ · ─"
        tk.Label(parent, text=deco, font=("Segoe UI Emoji",8),
                 bg=T["CARD"], fg=T["BORDER2"]).pack(pady=(0,4))

    def _sec_lbl(self, parent, text):
        tk.Label(parent, text=text, font=("Segoe UI",8,"bold"),
                 bg=T["CARD"], fg=T["SUBTEXT"]).pack(anchor="w", pady=(2,5))

    # ══════════════════════════════════════
    #  SECTION: AFK
    # ══════════════════════════════════════
    def _sec_afk(self, parent):
        body = self._card(parent, "AUTO AFK", "🤖", T["GREEN"])

        g = tk.Frame(body, bg=T["CARD"])
        g.pack(fill="x")
        self.afk_interval_var = tk.StringVar(value=str(self.settings["afk_interval"]))
        self.afk_keys_var     = tk.StringVar(value=",".join(self.settings["afk_keys"]))
        self.afk_hold_var     = tk.StringVar(value=str(self.settings["afk_hold_time"]))
        self.afk_random_var   = tk.StringVar(value=str(self.settings.get("afk_random_delay",0.5)))
        self.afk_countdown_var = tk.StringVar(value=str(self.settings.get("afk_countdown",3)))
        self._field(g, "Interval (detik):",   self.afk_interval_var,  0, 12)
        self._field(g, "Keys (pisah koma):",  self.afk_keys_var,      1, 16)
        self._field(g, "Hold time (detik):",  self.afk_hold_var,      2, 12)
        self._field(g, "Random delay ± (s):", self.afk_random_var,    3, 12)
        self._field(g, "Countdown (detik):",  self.afk_countdown_var, 4, 12)

        # Minimize checkbox
        ck_row = tk.Frame(body, bg=T["CARD"])
        ck_row.pack(fill="x", pady=(6,0))
        self.afk_minimize_var = tk.BooleanVar(value=self.settings.get("afk_minimize", True))
        cb = self._chk(ck_row, "🔽 Auto-minimize window saat AFK (WAJIB agar key ke Roblox)",
                       self.afk_minimize_var, T["GREEN"])
        cb.pack(side="left")

        # AFK info panel
        sp = tk.Frame(body, bg=T["BG3"],
                      highlightthickness=1, highlightbackground=T["BORDER"])
        sp.pack(fill="x", pady=(10,0))
        si = tk.Frame(sp, bg=T["BG3"], padx=12, pady=8)
        si.pack(fill="x")
        self.afk_cycle_var  = tk.StringVar(value="Cycle: 0")
        self.afk_status_var = tk.StringVar(value="⏸ Idle")
        self.afk_key_var    = tk.StringVar(value="Key: —")
        tk.Label(si, textvariable=self.afk_cycle_var,
                 font=("Consolas",11,"bold"), bg=T["BG3"], fg=T["GREEN"]).pack(side="left")
        tk.Label(si, textvariable=self.afk_key_var,
                 font=("Consolas",10), bg=T["BG3"], fg=T["ACCENT"]).pack(side="left", padx=(14,0))
        tk.Label(si, textvariable=self.afk_status_var,
                 font=("Consolas",10), bg=T["BG3"], fg=T["YELLOW"]).pack(side="right")

        self._sep(body)

        row = tk.Frame(body, bg=T["CARD"])
        row.pack(fill="x")
        ak = self.settings.get("hotkey_afk","k").upper()
        self.afk_btn = self._bigbtn(row, f"▶  MULAI AFK  [{ak}]",
                                    self._toggle_afk, T["GREEN"], 22)
        self.afk_btn.pack(side="left", padx=(0,8))
        self._btn(row, "💾 Simpan", self._save_afk_settings, T["ACCENT2"], 10).pack(side="left")

        # Tip box
        tip = tk.Frame(body, bg=T["BG3"], highlightthickness=1,
                       highlightbackground=T["BORDER"])
        tip.pack(fill="x", pady=(10,0))
        tk.Label(tip, text=(
            "💡 PENTING: Aktifkan 'Auto-minimize' agar keystroke AFK dikirim ke Roblox,\n"
            "   bukan ke aplikasi ini. Setelah klik mulai, pindah ke Roblox sebelum countdown habis."
        ), font=("Consolas",8), bg=T["BG3"], fg=T["SUBTEXT"],
            justify="left", padx=10, pady=6).pack(anchor="w")

    # ══════════════════════════════════════
    #  SECTION: MACRO RECORD
    # ══════════════════════════════════════
    def _sec_rec(self, parent):
        body = self._card(parent, "MACRO RECORD", "⏺", T["RED"])
        self.macro_status_var = tk.StringVar(value="Belum ada macro")
        tk.Label(body, textvariable=self.macro_status_var,
                 font=("Consolas",9), bg=T["CARD"], fg=T["SUBTEXT"]).pack(anchor="w", pady=(0,8))
        ck = tk.Frame(body, bg=T["CARD"])
        ck.pack(fill="x", pady=(0,8))
        self.record_mouse_var = tk.BooleanVar(value=self.settings["record_mouse"])
        self.record_kb_var    = tk.BooleanVar(value=self.settings["record_keyboard"])
        self._chk(ck, "🖱️ Mouse",    self.record_mouse_var, T["RED"]).pack(side="left", padx=(0,16))
        self._chk(ck, "⌨️ Keyboard", self.record_kb_var,    T["RED"]).pack(side="left")
        self._sep(body)
        br = tk.Frame(body, bg=T["CARD"])
        br.pack(fill="x")
        rk = self.settings.get("hotkey_record","c").upper()
        self.rec_btn = self._bigbtn(br, f"⏺  RECORD  [{rk}]",
                                    self._toggle_record, T["RED"], 20)
        self.rec_btn.pack(side="left", padx=(0,8))
        self._btn(br, "📂 Load", self._load_macro,  T["ACCENT2"], 9).pack(side="left", padx=(0,4))
        self._btn(br, "💾 Save", self._save_macro,  T["ACCENT2"], 9).pack(side="left")
        self.rec_hk_lbl = tk.Label(body,
            text=f"⌨️  [{rk}] toggle record di mana saja",
            font=("Consolas",8), bg=T["CARD"], fg=T["SUBTEXT"])
        self.rec_hk_lbl.pack(anchor="w", pady=(8,0))

    # ══════════════════════════════════════
    #  SECTION: MACRO PLAY
    # ══════════════════════════════════════
    def _sec_play(self, parent):
        body = self._card(parent, "MACRO PLAYBACK", "▶", T["ACCENT"])
        g = tk.Frame(body, bg=T["CARD"])
        g.pack(fill="x")
        self.macro_repeat_var     = tk.StringVar(value=str(self.settings["macro_repeat"]))
        self.macro_delay_var      = tk.StringVar(value=str(self.settings["macro_repeat_delay"]))
        self.macro_speed_var      = tk.StringVar(value=str(self.settings["macro_interval"]))
        self.macro_multiplier_var = tk.StringVar(value=str(self.settings.get("macro_speed_multiplier",1.0)))
        self._field(g, "Repeat (0=∞):",     self.macro_repeat_var,    0, 12)
        self._field(g, "Jeda repeat (s):",  self.macro_delay_var,     1, 12)
        self._field(g, "Speed factor:",     self.macro_speed_var,     2, 12)
        self._field(g, "Speed multiplier:", self.macro_multiplier_var,3, 12)
        tk.Label(body, text="  ↑ 1.0=normal · 2.0=2× cepat · 0.5=lambat",
                 font=("Consolas",8), bg=T["CARD"], fg=T["SUBTEXT"]).pack(anchor="w")
        sp = tk.Frame(body, bg=T["BG3"],
                      highlightthickness=1, highlightbackground=T["BORDER"])
        sp.pack(fill="x", pady=(10,0))
        si = tk.Frame(sp, bg=T["BG3"], padx=12, pady=8)
        si.pack(fill="x")
        self.macro_cycle_var = tk.StringVar(value="Play: 0")
        tk.Label(si, textvariable=self.macro_cycle_var,
                 font=("Consolas",11,"bold"), bg=T["BG3"], fg=T["ACCENT"]).pack(side="left")
        self._sep(body)
        pr = tk.Frame(body, bg=T["CARD"])
        pr.pack(fill="x")
        pk = self.settings.get("hotkey_play","x").upper()
        self.play_btn = self._bigbtn(pr, f"▶  PLAY MACRO  [{pk}]",
                                     self._toggle_play, T["ACCENT"], 22)
        self.play_btn.pack(side="left", padx=(0,8))
        self._btn(pr, "💾 Simpan", self._save_macro_settings, T["ACCENT2"], 10).pack(side="left")

    # ══════════════════════════════════════
    #  SECTION: CONFIG
    # ══════════════════════════════════════
    def _sec_config(self, parent):
        body = self._card(parent, "CONFIG & QUICK START", "⚙️", T["YELLOW"])

        # ── Quick Start ──
        self._sec_lbl(body, "🚀 QUICK START")
        qs = tk.Frame(body, bg=T["CARD"])
        qs.pack(fill="x", pady=(0,4))
        ak = self.settings.get("hotkey_afk","k").upper()
        pk = self.settings.get("hotkey_play","x").upper()
        rk = self.settings.get("hotkey_record","c").upper()
        self.afk_btn_cfg  = self._bigbtn(qs, f"▶ AFK [{ak}]",   self._toggle_afk,    T["GREEN"],   14)
        self.play_btn_cfg = self._bigbtn(qs, f"▶ MACRO [{pk}]", self._toggle_play,   T["ACCENT2"], 14)
        self.rec_btn_cfg  = self._bigbtn(qs, f"⏺ REC [{rk}]",   self._toggle_record, T["RED"],     14)
        self.afk_btn_cfg.pack(side="left",  padx=(0,5), expand=True, fill="x")
        self.play_btn_cfg.pack(side="left", padx=(0,5), expand=True, fill="x")
        self.rec_btn_cfg.pack(side="left",  expand=True, fill="x")

        self._sep(body)

        # ── TEMA ──
        self._sec_lbl(body, "🎨 TEMA APLIKASI")
        theme_row = tk.Frame(body, bg=T["CARD"])
        theme_row.pack(fill="x", pady=(0,6))

        # Cyber Blue button
        cyber_active = self.settings.get("theme","cyber") == "cyber"
        self.btn_theme_cyber = tk.Button(
            theme_row, text="⚡ Cyber Blue",
            command=lambda: self._set_theme("cyber"),
            font=("Segoe UI",9,"bold"),
            bg="#00e5ff" if cyber_active else T["CARD3"],
            fg="#000000" if cyber_active else T["SUBTEXT"],
            relief="flat", cursor="hand2", width=16, pady=7,
            activebackground="#00e5ff", activeforeground="#000000")
        self.btn_theme_cyber.pack(side="left", padx=(0,6), expand=True, fill="x")

        # Kemono button
        kemono_active = self.settings.get("theme","cyber") == "kemono"
        self.btn_theme_kemono = tk.Button(
            theme_row, text="🐾 Kemono",
            command=lambda: self._set_theme("kemono"),
            font=("Segoe UI",9,"bold"),
            bg="#ff7eb3" if kemono_active else T["CARD3"],
            fg="#000000" if kemono_active else T["SUBTEXT"],
            relief="flat", cursor="hand2", width=16, pady=7,
            activebackground="#ff7eb3", activeforeground="#000000")
        self.btn_theme_kemono.pack(side="left", expand=True, fill="x")

        tk.Label(body, text="Tema berubah langsung (restart otomatis)",
                 font=("Consolas",8), bg=T["CARD"], fg=T["SUBTEXT"]).pack(anchor="w", pady=(0,4))

        self._sep(body)

        # ── Hotkeys ──
        self._sec_lbl(body, "⌨️ HOTKEY GLOBAL")
        g = tk.Frame(body, bg=T["CARD"])
        g.pack(fill="x")
        self.cfg_stop_var   = tk.StringVar(value=self.settings.get("hotkey_stop",   "q"))
        self.cfg_afk_var    = tk.StringVar(value=self.settings.get("hotkey_afk",    "k"))
        self.cfg_play_var   = tk.StringVar(value=self.settings.get("hotkey_play",   "x"))
        self.cfg_record_var = tk.StringVar(value=self.settings.get("hotkey_record", "c"))
        self._field(g, "STOP semua:",  self.cfg_stop_var,   0, 5)
        self._field(g, "AFK toggle:",  self.cfg_afk_var,    1, 5)
        self._field(g, "PLAY toggle:", self.cfg_play_var,   2, 5)
        self._field(g, "REC toggle:",  self.cfg_record_var, 3, 5)
        self.hk_preview = tk.StringVar()
        self._refresh_hk_preview()
        tk.Label(body, textvariable=self.hk_preview,
                 font=("Consolas",8), bg=T["CARD"], fg=T["ACCENT"]).pack(anchor="w", pady=(4,6))
        self._btn(body, "💾 Simpan & Terapkan",
                  self._save_hotkeys, T["YELLOW"], 24).pack(anchor="w")
        for v in (self.cfg_stop_var, self.cfg_afk_var,
                  self.cfg_play_var, self.cfg_record_var):
            v.trace_add("write", lambda *_: self._refresh_hk_preview())

        self._sep(body)

        # ── Auto-stop ──
        self._sec_lbl(body, "⏱ AUTO-STOP TIMER")
        gt = tk.Frame(body, bg=T["CARD"])
        gt.pack(fill="x")
        self.auto_stop_var = tk.StringVar(value=str(self.settings.get("auto_stop_minutes",0)))
        self._field(gt, "Stop setelah (menit, 0=off):", self.auto_stop_var, 0, 8)
        self.auto_stop_remain = tk.StringVar(value="")
        tk.Label(body, textvariable=self.auto_stop_remain,
                 font=("Consolas",8), bg=T["CARD"], fg=T["ORANGE"]).pack(anchor="w", pady=(2,6))
        ra = tk.Frame(body, bg=T["CARD"])
        ra.pack(fill="x")
        self._btn(ra, "⏱ Aktifkan", self._start_auto_stop, T["ORANGE"], 14).pack(side="left", padx=(0,6))
        self._btn(ra, "✕ Batal",    self._cancel_auto_stop, T["RED"], 8).pack(side="left")

        self._sep(body)

        # ── Scheduler ──
        self._sec_lbl(body, "🕐 SCHEDULED START")
        gs = tk.Frame(body, bg=T["CARD"])
        gs.pack(fill="x")
        self.sched_time_var   = tk.StringVar(value=self.settings.get("scheduled_time","00:00"))
        self.sched_target_var = tk.StringVar(value=self.settings.get("scheduled_target","afk"))
        self._field(gs, "Mulai pukul (HH:MM):", self.sched_time_var, 0, 8)
        tk.Label(gs, text="Target:", font=("Segoe UI",9),
                 bg=T["CARD"], fg=T["SUBTEXT"]).grid(row=1, column=0, sticky="w", pady=3)
        cb = ttk.Combobox(gs, textvariable=self.sched_target_var,
                          values=["afk","macro","keduanya"],
                          state="readonly", width=12, font=("Consolas",9))
        cb.grid(row=1, column=1, sticky="w", padx=(8,0), pady=3)
        sty = ttk.Style()
        sty.configure("TCombobox",
                      fieldbackground=T["BG3"], background=T["BG3"],
                      foreground=T["TEXT"], selectbackground=T["CARD3"], borderwidth=0)
        self.sched_status = tk.StringVar(value="")
        tk.Label(body, textvariable=self.sched_status,
                 font=("Consolas",8), bg=T["CARD"], fg=T["TEAL"]).pack(anchor="w", pady=(2,6))
        rs = tk.Frame(body, bg=T["CARD"])
        rs.pack(fill="x")
        self._btn(rs, "🕐 Set Jadwal", self._start_scheduler, T["TEAL"], 16).pack(side="left", padx=(0,6))
        self._btn(rs, "✕ Batal",      self._cancel_scheduler, T["RED"],  8).pack(side="left")

        self._sep(body)
        self._btn(body, "⚠️  Reset Default", self._reset_settings, T["RED"], 18).pack(anchor="w")

    def _refresh_hk_preview(self):
        try:
            sk = (self.cfg_stop_var.get().strip()[:1] or "?").upper()
            ak = (self.cfg_afk_var.get().strip()[:1]  or "?").upper()
            pk = (self.cfg_play_var.get().strip()[:1] or "?").upper()
            rk = (self.cfg_record_var.get().strip()[:1] or "?").upper()
            self.hk_preview.set(f"[{sk}] Stop  [{ak}] AFK  [{pk}] Play  [{rk}] Rec")
        except Exception: pass

    # ══════════════════════════════════════
    #  SECTION: PRO TOOLS
    # ══════════════════════════════════════
    def _sec_protools(self, parent):
        body = self._card(parent, "PRO TOOLS", "🛠️", T["ACCENT3"])

        self._sec_lbl(body, "🖱️ MOUSE JIGGLER")
        tk.Label(body, text="Gerakkan mouse kecil untuk cegah idle kick",
                 font=("Consolas",8), bg=T["CARD"], fg=T["SUBTEXT"]).pack(anchor="w", pady=(0,8))
        gj = tk.Frame(body, bg=T["CARD"])
        gj.pack(fill="x")
        self.jiggle_r_var = tk.StringVar(value=str(self.settings.get("jiggle_radius",3)))
        self.jiggle_i_var = tk.StringVar(value=str(self.settings.get("jiggle_interval",30)))
        self._field(gj, "Radius (px):", self.jiggle_r_var, 0, 6)
        self._field(gj, "Interval (s):",self.jiggle_i_var, 1, 6)
        jr = tk.Frame(body, bg=T["CARD"])
        jr.pack(fill="x", pady=(8,0))
        self.jiggle_btn = self._btn(jr, "▶ Aktifkan Jiggler",
                                    self._toggle_jiggler, T["ACCENT3"], 20)
        self.jiggle_btn.pack(side="left")
        self.jiggle_lbl = tk.Label(jr, text="", font=("Consolas",8), bg=T["CARD"], fg=T["GREEN"])
        self.jiggle_lbl.pack(side="left", padx=(10,0))

        self._sep(body)

        self._sec_lbl(body, "🔍 WINDOW CHECK")
        tk.Label(body, text="Cek apakah Roblox sedang aktif",
                 font=("Consolas",8), bg=T["CARD"], fg=T["SUBTEXT"]).pack(anchor="w", pady=(0,8))
        self._btn(body, "🔍 Cek Window Aktif",
                  self._check_window, T["ACCENT2"], 22).pack(anchor="w")

        self._sep(body)

        self._sec_lbl(body, "📊 STATS SESSION")
        sf = tk.Frame(body, bg=T["BG3"],
                      highlightthickness=1, highlightbackground=T["BORDER2"])
        sf.pack(fill="x")
        si = tk.Frame(sf, bg=T["BG3"], padx=12, pady=8)
        si.pack(fill="x")
        self.stat_afk  = tk.StringVar(value="0")
        self.stat_mac  = tk.StringVar(value="0")
        self.stat_evts = tk.StringVar(value="0")
        for lbl, var, c in [
            ("AFK Cycles",   self.stat_afk,  T["GREEN"]),
            ("Macro Plays",  self.stat_mac,  T["ACCENT"]),
            ("Macro Events", self.stat_evts, T["YELLOW"]),
        ]:
            row = tk.Frame(si, bg=T["BG3"])
            row.pack(fill="x", pady=2)
            icon = T.get("ICON","⚡")
            tk.Label(row, text=f"{icon} {lbl}:", font=("Segoe UI",9),
                     bg=T["BG3"], fg=T["SUBTEXT"], width=16, anchor="w").pack(side="left")
            tk.Label(row, textvariable=var,
                     font=("Consolas",11,"bold"), bg=T["BG3"], fg=c).pack(side="left")
        self._btn(body, "🔄 Reset Stats",
                  self._reset_stats, T["BG3"], 16).pack(anchor="w", pady=(10,0))

    # ══════════════════════════════════════
    #  SECTION: DISCORD
    # ══════════════════════════════════════
    def _sec_discord(self, parent):
        body = self._card(parent, "DISCORD WEBHOOK", "🔔", T["ACCENT2"])
        self.webhook_en_var = tk.BooleanVar(value=self.settings["webhook_enabled"])
        self._chk(body, "Aktifkan laporan otomatis ke Discord",
                  self.webhook_en_var, T["ACCENT2"]).pack(anchor="w", pady=(0,10))
        g = tk.Frame(body, bg=T["CARD"])
        g.pack(fill="x")
        g.columnconfigure(1, weight=1)
        self.webhook_url_var = tk.StringVar(value=self.settings["webhook_url"])
        self.webhook_int_var = tk.StringVar(value=str(self.settings["webhook_report_interval"]))
        tk.Label(g, text="Webhook URL:", font=("Segoe UI",9),
                 bg=T["CARD"], fg=T["SUBTEXT"]).grid(row=0, column=0, sticky="w", pady=3)
        tk.Entry(g, textvariable=self.webhook_url_var,
                 font=("Consolas",9), bg=T["BG3"], fg=T["TEXT"],
                 insertbackground=T["ACCENT"], relief="flat", width=36,
                 highlightthickness=1, highlightbackground=T["BORDER2"]
                 ).grid(row=0, column=1, sticky="ew", padx=(8,0), pady=3)
        tk.Label(g, text="Interval (menit):", font=("Segoe UI",9),
                 bg=T["CARD"], fg=T["SUBTEXT"]).grid(row=1, column=0, sticky="w", pady=3)
        tk.Entry(g, textvariable=self.webhook_int_var,
                 font=("Consolas",9), bg=T["BG3"], fg=T["TEXT"],
                 insertbackground=T["ACCENT"], relief="flat", width=10,
                 highlightthickness=1, highlightbackground=T["BORDER2"]
                 ).grid(row=1, column=1, sticky="w", padx=(8,0), pady=3)
        self._sep(body)
        br = tk.Frame(body, bg=T["CARD"])
        br.pack(fill="x")
        self._btn(br, "💾 Simpan",       self._save_webhook,  T["ACCENT2"], 11).pack(side="left", padx=(0,6))
        self._btn(br, "📤 Test",          self._test_webhook,  T["YELLOW"],  8).pack(side="left", padx=(0,6))
        self._btn(br, "📊 Kirim Laporan", self._send_report,   T["ORANGE"], 16).pack(side="left")
        tk.Label(body,
                 text="Discord → Settings → Integrations → Webhooks → New Webhook",
                 font=("Consolas",8), bg=T["CARD"], fg=T["SUBTEXT"],
                 wraplength=340, justify="left").pack(anchor="w", pady=(10,0))

    # ══════════════════════════════════════
    #  LOGGING
    # ══════════════════════════════════════
    def log(self, msg):
        def _do():
            ts  = datetime.now().strftime("%H:%M:%S")
            tag = ("ok"    if "✅" in msg else
                   "error" if "❌" in msg else
                   "warn"  if "⚠️" in msg else
                   "paw"   if ("🐾" in msg or "nyaa" in msg.lower()) else
                   "info")
            self.log_text.configure(state="normal")
            self.log_text.insert("end", f"[{ts}] {msg}\n", tag)
            self.log_text.see("end")
            self.log_text.configure(state="disabled")
        self.root.after(0, _do)

    def _clear_log(self):
        self.log_text.configure(state="normal")
        self.log_text.delete("1.0", "end")
        self.log_text.configure(state="disabled")

    # ══════════════════════════════════════
    #  BUTTON SYNC
    # ══════════════════════════════════════
    def _sync_afk(self, on):
        ak = self.settings.get("hotkey_afk","k").upper()
        t  = f"⏹  STOP AFK  [{ak}]" if on else f"▶  MULAI AFK  [{ak}]"
        c  = T["RED"] if on else T["GREEN"]
        fg = "#ffffff" if on else "#000000"
        for b in (self.afk_btn, self.afk_btn_cfg):
            self.root.after(0, b.configure, {"text":t, "bg":c, "fg":fg})
        self._dot("afk", on, T["GREEN"])

    def _sync_play(self, on):
        pk = self.settings.get("hotkey_play","x").upper()
        t  = f"⏹  STOP PLAY  [{pk}]" if on else f"▶  PLAY MACRO  [{pk}]"
        c  = T["RED"] if on else T["ACCENT"]
        fg = "#ffffff" if on else "#000000"
        for b in (self.play_btn, self.play_btn_cfg):
            self.root.after(0, b.configure, {"text":t, "bg":c, "fg":fg})
        self._dot("mac", on, T["ACCENT"])

    def _sync_rec(self, on):
        rk = self.settings.get("hotkey_record","c").upper()
        t  = f"⏹  STOP REC  [{rk}]" if on else f"⏺  RECORD  [{rk}]"
        c  = T["YELLOW"] if on else T["RED"]
        fg = "#000000" if on else "#ffffff"
        for b in (self.rec_btn, self.rec_btn_cfg):
            self.root.after(0, b.configure, {"text":t, "bg":c, "fg":fg})
        self._dot("rec", on, T["RED"])

    # ══════════════════════════════════════
    #  🤖 AFK — FIXED (pynput + minimize)
    # ══════════════════════════════════════
    def _toggle_afk(self):
        if not self.afk_running: self._start_afk()
        else:                    self._stop_afk()

    def _start_afk(self):
        self._save_afk_settings()
        cd = int(self.settings.get("afk_countdown", 3))
        do_minimize = self.settings.get("afk_minimize", True)

        # Jalankan countdown di thread, baru mulai AFK setelah selesai
        def _pre():
            # Countdown UI
            for i in range(cd, 0, -1):
                self.root.after(0, self.afk_status_var.set, f"⏳ Mulai dalam {i}...")
                self.root.after(0, self.afk_key_var.set, f"Key: [siap-siap]")
                time.sleep(1)

            # Minimize window agar keystroke ke Roblox
            if do_minimize:
                self.root.after(0, self.root.iconify)
                time.sleep(0.3)   # tunggu minimize selesai

            # Mulai AFK
            self._afk_stop_evt.clear()
            self.afk_running = True
            self.root.after(0, self._sync_afk, True)
            self.log("🤖 AFK dimulai!")
            self._afk_loop()

        threading.Thread(target=_pre, daemon=True).start()

        # Update UI sebelum countdown
        self.root.after(0, self.afk_status_var.set, f"⏳ Countdown {cd}s...")

    def _stop_afk(self):
        self.afk_running = False
        self._afk_stop_evt.set()
        self._sync_afk(False)
        # Restore window jika diminimize
        if self.settings.get("afk_minimize", True):
            self.root.after(200, self.root.deiconify)
        self.root.after(0, self.afk_status_var.set, "⏸ Idle")
        self.root.after(0, self.afk_key_var.set,    "Key: —")
        self.log("🤖 AFK dihentikan")

    def _afk_loop(self):
        """
        AFK loop — menggunakan pynput.keyboard.Controller
        ✅ pynput kirim ke window yang aktif (Roblox setelah minimize)
        ✅ threading.Event untuk stop bersih
        ✅ perf_counter untuk timing presisi
        ✅ random delay natural
        ✅ semua key dilepas saat stop
        """
        keys     = [k.strip() for k in self.settings.get("afk_keys",["a","d"]) if k.strip()]
        if not keys: keys = ["a","d"]
        interval = max(0.5,  float(self.settings.get("afk_interval", 5)))
        hold     = max(0.05, float(self.settings.get("afk_hold_time", 0.15)))
        rand_max = max(0.0,  float(self.settings.get("afk_random_delay", 0.5)))
        idx = cycle = 0
        kc  = self._kc_afk   # pynput Controller

        while not self._afk_stop_evt.is_set():
            key = keys[idx % len(keys)]

            # Tampilkan UI
            self.root.after(0, self.afk_status_var.set, f"⌨️  [{key.upper()}] ditekan")
            self.root.after(0, self.afk_key_var.set,    f"Key: [{key.upper()}]")

            # Tekan key via pynput (bukan pyautogui)
            try:
                kc.press(key)
            except Exception as ex:
                self.log(f"⚠️  press [{key}]: {ex}")

            # Hold — interruptible
            t_end = time.perf_counter() + hold
            while time.perf_counter() < t_end:
                if self._afk_stop_evt.is_set(): break
                time.sleep(min(0.01, t_end - time.perf_counter()))

            # Lepas key
            try:
                kc.release(key)
            except Exception as ex:
                self.log(f"⚠️  release [{key}]: {ex}")

            idx += 1
            if idx % len(keys) == 0:
                cycle += 1
                self.reporter.increment_afk()
                self.root.after(0, self.afk_cycle_var.set, f"Cycle: {cycle}")
                self.root.after(0, self.stat_afk.set, str(cycle))

            # Tunggu interval
            self.root.after(0, self.afk_status_var.set, "💤 Menunggu...")
            jeda = interval + (random.uniform(-rand_max, rand_max) if rand_max > 0 else 0)
            jeda = max(0.3, jeda)
            t_end = time.perf_counter() + jeda
            while time.perf_counter() < t_end:
                if self._afk_stop_evt.is_set(): break
                time.sleep(min(0.05, t_end - time.perf_counter()))

        # Pastikan semua key dilepas
        for k in keys:
            try: kc.release(k)
            except Exception: pass

        self.afk_running = False

    def _save_afk_settings(self):
        try:
            self.settings["afk_interval"]    = float(self.afk_interval_var.get())
            self.settings["afk_keys"]        = [k.strip() for k in self.afk_keys_var.get().split(",") if k.strip()]
            self.settings["afk_hold_time"]   = float(self.afk_hold_var.get())
            self.settings["afk_random_delay"] = float(self.afk_random_var.get())
            self.settings["afk_countdown"]   = int(self.afk_countdown_var.get())
            self.settings["afk_minimize"]    = self.afk_minimize_var.get()
            save_settings(self.settings)
            self.log("💾 Setting AFK disimpan")
        except ValueError as e:
            messagebox.showerror("Error", f"Format salah: {e}")

    # ══════════════════════════════════════
    #  MACRO RECORD
    # ══════════════════════════════════════
    def _toggle_record(self):
        if not self.macro_recording:
            if self.macro_playing:
                messagebox.showwarning("⚠️","Stop Play dulu sebelum Record"); return
            self.macro_recording = True
            self._sync_rec(True)
            self.log("⏺  Rekaman dimulai...")
            self.recorder.start(
                record_mouse=self.record_mouse_var.get(),
                record_kb=self.record_kb_var.get())
        else:
            self.recorder.stop()
            self.macro_recording = False
            self._sync_rec(False)
            n = self.recorder.count()
            self.macro_status_var.set(f"{n} event terekam")
            self.root.after(0, self.stat_evts.set, str(n))
            self.log(f"⏹  Rekaman selesai — {n} event")

    def _save_macro(self):
        if self.recorder.count() == 0:
            messagebox.showinfo("Info","Belum ada macro"); return
        self.recorder.save("macro.json")
        self.log("💾 Macro disimpan → macro.json")

    def _load_macro(self):
        if self.recorder.load("macro.json"):
            n = self.recorder.count()
            self.macro_status_var.set(f"{n} event (dari file)")
            self.root.after(0, self.stat_evts.set, str(n))
            self.log(f"📂 Macro dimuat — {n} event")
        else:
            messagebox.showerror("Error","File macro.json tidak ditemukan!")

    # ══════════════════════════════════════
    #  MACRO PLAY
    # ══════════════════════════════════════
    def _toggle_play(self):
        if not self.macro_playing:
            if self.recorder.count() == 0:
                messagebox.showinfo("Info","Rekam atau load macro dulu"); return
            self._save_macro_settings()
            self.macro_playing = True
            self._sync_play(True)
            self.log("▶  Macro berjalan...")
            self.player = MacroPlayer(
                self.recorder, self.settings,
                on_cycle=self._on_mac_cycle,
                on_done=self._on_mac_done)
            self.player.start()
        else:
            if self.player: self.player.stop()

    def _on_mac_cycle(self, c):
        self.reporter.increment_macro()
        self.root.after(0, self.macro_cycle_var.set, f"Play: {c}")
        self.root.after(0, self.stat_mac.set, str(c))

    def _on_mac_done(self):
        self.macro_playing = False
        self._sync_play(False)
        self.log("✅ Macro selesai")

    def _save_macro_settings(self):
        try:
            self.settings["macro_repeat"]           = int(self.macro_repeat_var.get())
            self.settings["macro_repeat_delay"]     = float(self.macro_delay_var.get())
            self.settings["macro_interval"]         = float(self.macro_speed_var.get())
            self.settings["macro_speed_multiplier"] = float(self.macro_multiplier_var.get())
            self.settings["record_mouse"]           = self.record_mouse_var.get()
            self.settings["record_keyboard"]        = self.record_kb_var.get()
            save_settings(self.settings)
            self.log("💾 Setting macro disimpan")
        except ValueError as e:
            messagebox.showerror("Error", f"Format salah: {e}")

    # ══════════════════════════════════════
    #  THEME SWITCH
    # ══════════════════════════════════════
    def _set_theme(self, name):
        if self.settings.get("theme") == name:
            return
        self.settings["theme"] = name
        save_settings(self.settings)
        # Restart proses untuk apply tema baru
        self._do_restart()

    def _do_restart(self):
        self.log("🔄 Menerapkan tema baru — restart sekarang...")
        self.root.after(400, self._restart_process)

    def _restart_process(self):
        self.afk_running = False
        self._afk_stop_evt.set()
        self.jiggle_running    = False
        self.auto_stop_running = False
        self.scheduler_running = False
        if self.player: self.player.stop()
        try: keyboard.unhook_all()
        except: pass
        try:
            os.execl(sys.executable, sys.executable, *sys.argv)
        except Exception as e:
            messagebox.showerror("Restart Gagal",
                f"Gagal restart otomatis: {e}\nSilakan tutup dan buka ulang aplikasi.")

    # ══════════════════════════════════════
    #  AUTO-STOP
    # ══════════════════════════════════════
    def _start_auto_stop(self):
        try:
            mins = int(self.auto_stop_var.get())
            if mins <= 0: self.log("⚠️  Auto-stop: menit harus > 0"); return
        except ValueError:
            messagebox.showerror("Error","Format menit salah!"); return
        self.auto_stop_running = True
        stop_at = datetime.now() + timedelta(minutes=mins)
        self.log(f"⏱ Auto-stop → {stop_at.strftime('%H:%M:%S')}")

        def _run():
            while self.auto_stop_running:
                rem = (stop_at - datetime.now()).total_seconds()
                if rem <= 0:
                    self.root.after(0, self.auto_stop_remain.set, "")
                    self.log("⏱ Auto-stop: menghentikan semua...")
                    if self.afk_running:                    self.root.after(0, self._stop_afk)
                    if self.macro_playing and self.player:  self.root.after(0, self.player.stop)
                    if self.macro_recording:                self.root.after(0, self._toggle_record)
                    self.auto_stop_running = False; break
                h,r = divmod(int(rem),3600); m,s = divmod(r,60)
                self.root.after(0, self.auto_stop_remain.set, f"⏳ {h:02d}:{m:02d}:{s:02d}")
                time.sleep(1)
        threading.Thread(target=_run, daemon=True).start()

    def _cancel_auto_stop(self):
        self.auto_stop_running = False
        self.auto_stop_remain.set("")
        self.log("⏱ Auto-stop dibatalkan")

    # ══════════════════════════════════════
    #  SCHEDULER
    # ══════════════════════════════════════
    def _start_scheduler(self):
        ts = self.sched_time_var.get().strip()
        tg = self.sched_target_var.get()
        try:
            h, m = map(int, ts.split(":")[:2])
            assert 0 <= h < 24 and 0 <= m < 60
        except Exception:
            messagebox.showerror("Error","Format waktu salah! HH:MM"); return
        now = datetime.now()
        dt  = now.replace(hour=h, minute=m, second=0, microsecond=0)
        if dt <= now: dt += timedelta(days=1)
        self.scheduler_running = True
        self._dot("sch", True, T["TEAL"])
        self.sched_status.set(f"⏰ {dt.strftime('%d/%m %H:%M')}")
        self.log(f"🕐 Scheduler → {tg.upper()} pada {dt.strftime('%H:%M')}")

        def _run():
            while self.scheduler_running:
                rem = (dt - datetime.now()).total_seconds()
                if rem <= 0:
                    self.log(f"🕐 Memulai {tg.upper()}...")
                    if tg in ("afk","keduanya")   and not self.afk_running:
                        self.root.after(0, self._start_afk)
                    if tg in ("macro","keduanya") and not self.macro_playing:
                        self.root.after(0, self._toggle_play)
                    self.scheduler_running = False
                    self.root.after(0, self.sched_status.set, "✅ Selesai")
                    self._dot("sch", False); break
                m_, s_ = divmod(int(rem), 60)
                h_ = 0
                if m_ >= 60: h_, m_ = divmod(m_, 60)
                disp = f"⏰ {h_:02d}:{m_:02d}:{s_:02d}" if h_ else f"⏰ {m_:02d}:{s_:02d}"
                self.root.after(0, self.sched_status.set, disp)
                time.sleep(1)
        threading.Thread(target=_run, daemon=True).start()

    def _cancel_scheduler(self):
        self.scheduler_running = False
        self.sched_status.set("")
        self._dot("sch", False)
        self.log("🕐 Scheduler dibatalkan")

    # ══════════════════════════════════════
    #  MOUSE JIGGLER
    # ══════════════════════════════════════
    def _toggle_jiggler(self):
        if not self.jiggle_running:
            try:
                r = int(self.jiggle_r_var.get())
                i = int(self.jiggle_i_var.get())
            except ValueError:
                messagebox.showerror("Error","Format radius/interval salah"); return
            self.jiggle_running = True
            self.jiggle_btn.configure(text="⏹ Stop Jiggler", bg=T["RED"], fg="#ffffff")
            self.jiggle_lbl.configure(text="● Aktif", fg=T["GREEN"])
            self._dot("jig", True, T["GREEN"])
            self.log(f"🖱️  Jiggler aktif — {r}px tiap {i}s")
            threading.Thread(target=self._jiggle_loop, args=(r,i), daemon=True).start()
        else:
            self.jiggle_running = False
            self.jiggle_btn.configure(text="▶ Aktifkan Jiggler",
                                      bg=T["ACCENT3"], fg="#000000")
            self.jiggle_lbl.configure(text="")
            self._dot("jig", False)
            self.log("🖱️  Jiggler dimatikan")

    def _jiggle_loop(self, radius, interval):
        while self.jiggle_running:
            try:
                cx, cy = pyautogui.position()
                pyautogui.moveTo(cx+random.randint(-radius,radius),
                                 cy+random.randint(-radius,radius), duration=0.08)
                time.sleep(0.12)
                pyautogui.moveTo(cx, cy, duration=0.08)
            except Exception: pass
            end = time.time()+interval
            while self.jiggle_running and time.time()<end:
                time.sleep(0.2)

    # ══════════════════════════════════════
    #  WINDOW CHECK
    # ══════════════════════════════════════
    def _check_window(self):
        try:
            import ctypes
            hwnd  = ctypes.windll.user32.GetForegroundWindow()
            buf   = ctypes.create_unicode_buffer(256)
            ctypes.windll.user32.GetWindowTextW(hwnd, buf, 256)
            title = buf.value or "(tidak diketahui)"
            if "roblox" in title.lower():
                self.log(f"✅ [{title}] — Roblox terdeteksi!")
                messagebox.showinfo("✅ Roblox Terdeteksi",
                                    f"Window: {title}\n\nRoblox aktif! Siap untuk AFK/Macro.")
            else:
                self.log(f"⚠️  [{title}] — Bukan Roblox")
                messagebox.showwarning("⚠️ Bukan Roblox",
                                       f"Window aktif:\n{title}\n\nKlik Roblox dulu!")
        except Exception as e:
            self.log(f"❌ Gagal cek window: {e}")

    # ══════════════════════════════════════
    #  STATS
    # ══════════════════════════════════════
    def _reset_stats(self):
        self.stat_afk.set("0"); self.stat_mac.set("0"); self.stat_evts.set("0")
        self.reporter.macro_count = 0; self.reporter.afk_count = 0
        self.log("🔄 Stats direset")

    # ══════════════════════════════════════
    #  WEBHOOK
    # ══════════════════════════════════════
    def _save_webhook(self):
        try:
            self.settings["webhook_url"]             = self.webhook_url_var.get().strip()
            self.settings["webhook_report_interval"] = int(self.webhook_int_var.get())
            self.settings["webhook_enabled"]         = self.webhook_en_var.get()
            save_settings(self.settings)
            self.log("💾 Setting webhook disimpan")
            self.reporter.stop()
            self.reporter = DiscordReporter(self)
            if self.settings["webhook_enabled"] and self.settings["webhook_url"]:
                self.reporter.start()
                self.log(f"🔔 Reporter aktif — tiap {self.settings['webhook_report_interval']} menit")
        except ValueError as e:
            messagebox.showerror("Error",f"Format salah: {e}")

    def _test_webhook(self):
        url = self.webhook_url_var.get().strip()
        if not url:
            messagebox.showwarning("⚠️","Masukkan URL dulu"); return
        self.log("📤 Test webhook...")
        name = T.get("NAME","Cyber Blue")
        def _send():
            try:
                r = requests.post(url, json={"embeds":[{
                    "title": f"✅ Test Webhook — {name}",
                    "description": "Roblox Macro Tool v5.0 terhubung ke Discord!",
                    "color": 0x00e5ff if "cyber" in name.lower() else 0xff7eb3,
                    "footer": {"text":"by rezkiplay"}}]}, timeout=5)
                self.log("✅ Test berhasil!" if r.status_code==204 else f"⚠️  HTTP {r.status_code}")
            except Exception as e:
                self.log(f"❌ Test gagal: {e}")
        threading.Thread(target=_send, daemon=True).start()

    def _send_report(self):
        self.log("📊 Kirim laporan manual...")
        threading.Thread(target=self.reporter.send_report, daemon=True).start()

    # ══════════════════════════════════════
    #  HOTKEYS
    # ══════════════════════════════════════
    def _save_hotkeys(self):
        sk = self.cfg_stop_var.get().strip()[:1].lower()
        ak = self.cfg_afk_var.get().strip()[:1].lower()
        pk = self.cfg_play_var.get().strip()[:1].lower()
        rk = self.cfg_record_var.get().strip()[:1].lower()
        keys = [sk,ak,pk,rk]
        if not all(keys):
            messagebox.showerror("Error","Semua hotkey harus diisi"); return
        if len(set(keys)) != 4:
            messagebox.showerror("Error","Semua hotkey harus berbeda"); return
        self.settings.update({"hotkey_stop":sk,"hotkey_afk":ak,
                               "hotkey_play":pk,"hotkey_record":rk})
        save_settings(self.settings)
        self._register_hotkeys()
        self._rebuild_hdr_badges()
        self.afk_btn.configure(text=f"▶  MULAI AFK  [{ak.upper()}]")
        self.afk_btn_cfg.configure(text=f"▶ AFK [{ak.upper()}]")
        self.play_btn.configure(text=f"▶  PLAY MACRO  [{pk.upper()}]")
        self.play_btn_cfg.configure(text=f"▶ MACRO [{pk.upper()}]")
        self.rec_btn.configure(text=f"⏺  RECORD  [{rk.upper()}]")
        self.rec_btn_cfg.configure(text=f"⏺ REC [{rk.upper()}]")
        self.rec_hk_lbl.configure(text=f"⌨️  [{rk.upper()}] toggle record di mana saja")
        self.log(f"⌨️  Hotkey → Stop:[{sk.upper()}] AFK:[{ak.upper()}] Play:[{pk.upper()}] Rec:[{rk.upper()}]")
        messagebox.showinfo("✅ Berhasil",
            f"Hotkey diperbarui!\n\n"
            f"[{sk.upper()}] Stop Semua\n"
            f"[{ak.upper()}] Toggle AFK\n"
            f"[{pk.upper()}] Toggle Macro Play\n"
            f"[{rk.upper()}] Toggle Record")

    def _reset_settings(self):
        if messagebox.askyesno("Reset?","Yakin reset semua pengaturan ke default?"):
            self.settings = DEFAULT_SETTINGS.copy()
            save_settings(self.settings)
            self.log("🔄 Direset ke default — restart...")
            self._do_restart()

    def _register_hotkeys(self):
        try: keyboard.unhook_all()
        except Exception: pass
        sk = self.settings.get("hotkey_stop",   "q")
        ak = self.settings.get("hotkey_afk",    "k")
        pk = self.settings.get("hotkey_play",   "x")
        rk = self.settings.get("hotkey_record", "c")

        def on_stop():
            did = False
            if self.afk_running:                    self.root.after(0, self._stop_afk); did = True
            if self.macro_playing and self.player:  self.root.after(0, self.player.stop); did = True
            if self.macro_recording:                self.root.after(0, self._toggle_record); did = True
            if did: self.log(f"⛔ Stop semua via [{sk.upper()}]")

        keyboard.add_hotkey(sk, on_stop)
        keyboard.add_hotkey(ak, lambda: self.root.after(0, self._toggle_afk))
        keyboard.add_hotkey(pk, lambda: self.root.after(0, self._toggle_play))
        keyboard.add_hotkey(rk, lambda: self.root.after(0, self._toggle_record))

    # ══════════════════════════════════════
    #  CLOSE
    # ══════════════════════════════════════
    def _on_close(self):
        self.afk_running = False
        self._afk_stop_evt.set()
        self.jiggle_running    = False
        self.auto_stop_running = False
        self.scheduler_running = False
        if self.player: self.player.stop()
        if self.reporter:
            self.reporter.send_report(final=True)
            self.reporter.stop()
        try: keyboard.unhook_all()
        except: pass
        self.root.destroy()

# ─────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────
if __name__ == "__main__":
    root = tk.Tk()
    app  = RobloxMacroApp(root)
    root.mainloop()
