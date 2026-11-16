"""Shared colors, fonts and drawing helpers for the Streamy interface."""

import sys
import tkinter.font as tkfont
BG = "#0c0f1c"      
# main background (night blue)
PANEL = "#1a1d29"   # side panels
CARD = "#252833"    
# cards and input fields
BLUE = "#0072d2"    
TEXT = "#f9f9f9"
MUTED = "#a5a8b4"
GOLD = "#f5c518"    
RED = "#e5484d"     
_font_family = None
# accent color (buttons)
# stars
# errors
POSTER_COLORS = [
("#1b3a6b", "#0b1530"), ("#3b2a63", "#120c26"), ("#8a3a5c", "#2b0f1f"),
("#2f5a46", "#0c1f17"), ("#8a5a24", "#2a1806"), ("#4a6b23", "#15200a"),
("#7a1f2b", "#22070c"), ("#35607f", "#0d1b26"), ("#3d3d55", "#101018"),
("#5a3b2a", "#1a0f09"),
]

def font(size=10, weight="normal", slant="roman"):

    """Return a font tuple using the best font available on this computer."""
    global _font_family
    if _font_family is None:
        available = set(tkfont.families())

        for name in ("Segoe UI", "Helvetica Neue", "DejaVu Sans", "Arial"):
            if name in available:
                _font_family = name
                break
        else:
            _font_family = "TkDefaultFont"
    return (_font_family, size, weight, slant)

def poster_colors(title_id):
    return POSTER_COLORS[(title_id or 0) % len(POSTER_COLORS)]

def draw_gradient(canvas, width, height, top, bottom):

    """Draw a vertical color gradient on a canvas."""
    t = [int(top[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(bottom[i:i + 2], 16) for i in (1, 3, 5)]
    for y in range(height):
        r = y / height
        color = "#%02x%02x%02x" % tuple(int(t[i] + (b[i] - t[i]) * r) for i in range(3))
        canvas.create_line(0, y, width, y, fill=color)

def stars(n):
    n = int(n + 0.5)
    return "★" * n + "☆" * (5 - n)

def setup_styles(root):

    """Dark style for ttk widgets (entries, comboboxes, scrollbars)."""
    from tkinter import ttk
    style = ttk.Style(root)
    style.theme_use("clam")
    style.configure("Dark.TEntry", fieldbackground=CARD, foreground=TEXT, insertcolor=TEXT,bordercolor=CARD, lightcolor=CARD, darkcolor=CARD, padding=6)
    style.configure("Dark.TCombobox", fieldbackground=CARD, background=CARD, foreground=TEXT, arrowcolor=TEXT, bordercolor=CARD, lightcolor=CARD, darkcolor=CARD, padding=4)
    style.map("Dark.TCombobox", fieldbackground=[("readonly", CARD)], foreground=[("readonly", TEXT)], selectbackground=[("readonly", CARD)], selectforeground=[("readonly", TEXT)])

    style.configure("Dark.Vertical.TScrollbar", background=CARD, troughcolor=BG, bordercolor=BG, arrowcolor=MUTED, lightcolor=CARD, darkcolor=CARD, gripcount=0)
    style.map("Dark.Vertical.TScrollbar", background=[("active", MUTED), ("!active", CARD)])
    root.option_add("*TCombobox*Listbox.background", CARD)
    root.option_add("*TCombobox*Listbox.foreground", TEXT)
IS_MAC = sys.platform == "darwin"