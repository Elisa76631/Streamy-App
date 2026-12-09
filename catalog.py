"""Main window: Disney+-style catalog with details, reviews and trailer playback."""
import os
import subprocess
import sys
import tkinter as tk
from tkinter import messagebox, ttk
import database
from dialogs import AddTitleDialog
from models import TVShow
from posters import load_backdrop, load_poster, load_thumbnail
from theme import (BG, BLUE, CARD, GOLD, MUTED, PANEL, TEXT, draw_gradient, font, poster_colors, stars)
POSTER_W, POSTER_H, COLUMNS = 150, 210, 5
WHEEL_STEP = 60  # pixels scrolled per mouse wheel notch
THUMB_W, THUMB_H, HERO_H = 104, 156, 192  # poster in the details panel (2:3 ratio) and its header height

class CatalogWindow(tk.Frame):
     
    def __init__(self, master, username):

            super().__init__(master, bg=BG)
            self.username = username
            self.titles = []
            self.selected = None
            self.filter = "HOME"
            self.columns = COLUMNS
            self._build_navbar()
            self._build_filters()
            body = tk.Frame(self, bg=BG)
            body.pack(fill="both", expand=True, padx=28, pady=(6, 18))
            self._build_grid(body)
            self.details = tk.Frame(body, bg=PANEL, width=340)
            self.details.pack(side="right", fill="y", padx=(18, 0))
            self.details.pack_propagate(False)
            self.refresh()

    def _build_filters(self):
        bar = tk.Frame(self, bg=BG)
        bar.pack(fill="x", padx=28, pady=(0, 6))
        self.genre_var = tk.StringVar(value="All genres")
        self.year_var = tk.StringVar(value="All years")
        self.rating_var = tk.StringVar(value="All ratings")
        self.genre_box = ttk.Combobox(bar, textvariable=self.genre_var, state="readonly", style="Dark.TCombobox", width=14)
        year_box = ttk.Combobox(bar, textvariable=self.year_var, state="readonly", style="Dark.TCombobox", width=12,
                                values=["All years", "2020s", "2010s", "2000s", "Before 2000"])
        rating_box = ttk.Combobox(bar, textvariable=self.rating_var, state="readonly", style="Dark.TCombobox", width=12,
                                  values=["All ratings", "5 stars", "4+ stars", "3+ stars", "2+ stars"])
        for box in (self.genre_box, year_box, rating_box):
            box.pack(side="left", padx=(0, 10))
            box.bind("<<ComboboxSelected>>", lambda e: self.show_posters())
        tk.Button(bar, text="RESET", command=self.reset_filters, bg=PANEL, fg=TEXT, relief="flat", font=font(9, "bold"), padx=10, cursor="hand2").pack(side="left")

    def reset_filters(self):
        self.genre_var.set("All genres")
        self.year_var.set("All years")
        self.rating_var.set("All ratings")
        self.show_posters()

    # ---------- Layout ----------
    def _build_navbar(self):

        nav = tk.Frame(self, bg=BG)
        nav.pack(fill="x", padx=28, pady=(14, 8))
        tk.Label(nav, text="streamy", bg=BG, fg=TEXT, font=font(22, "bold", "italic")).pack(side="left")
        tk.Label(nav, text="+", bg=BG, fg=BLUE, font=font(22, "bold")).pack(side="left", padx=(0, 26))
        self.nav_labels = {}
        for item in ("HOME", "FILMS", "TV SHOWS"):
            label = tk.Label(nav, text=item, bg=BG, fg=MUTED, font=font(10, "bold"), cursor="hand2")
            label.pack(side="left", padx=12)
            label.bind("<Button-1>", lambda e, i=item: self.set_filter(i))
            self.nav_labels[item] = label
        tk.Button(nav, text="+  ADD TITLE", command=self.open_add_dialog, bg=BLUE, fg=TEXT, activebackground="#0483ee", activeforeground=TEXT, relief="flat", font=font(10, "bold"), padx=16, pady=6, cursor="hand2").pack(side="right")
        tk.Button(nav, text="⟳  REFRESH", command=self.refresh, bg=PANEL, fg=TEXT, activebackground=CARD, activeforeground=TEXT, relief="flat", font=font(10, "bold"), padx=14, pady=6, cursor="hand2").pack(side="right", padx=(0, 10))
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *args: self.show_posters())
        search = ttk.Entry(nav, textvariable=self.search_var, style="Dark.TEntry", width=24)
        search.pack(side="right", padx=14)
        tk.Label(nav, text="Search", bg=BG, fg=MUTED, font=font(9)).pack(side="right")

    def _build_grid(self, parent):

        """Scrollable area that holds the posters."""
        wrapper = tk.Frame(parent, bg=BG)
        wrapper.pack(side="left", fill="both", expand=True)
        # yscrollincrement=1: one scroll "unit" = 1 pixel, for smooth touchpad scrolling
        self.canvas = tk.Canvas(wrapper, bg=BG, highlightthickness=0, yscrollincrement=1)
        scrollbar = ttk.Scrollbar(wrapper, orient="vertical", command=self.canvas.yview, style="Dark.Vertical.TScrollbar")
        self.grid_frame = tk.Frame(self.canvas, bg=BG)
        self.grid_frame.bind("<Configure>", lambda e: 
self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.create_window((0, 0), window=self.grid_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=scrollbar.set)
        self.canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.canvas.bind("<Configure>", self._on_resize)
        self._scroll_rest = 0.0
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)                       # mouse wheel (and touchpad on Tk 8.6)
        self.canvas.bind_all("<Button-4>", lambda e: self._scroll_pixels(-WHEEL_STEP))  # Linux
        self.canvas.bind_all("<Button-5>", lambda e: self._scroll_pixels(WHEEL_STEP))
        try:
            self.canvas.bind_all("<TouchpadScroll>", self._on_touchpad)                 # two-finger scroll (Tk 9)
        except tk.TclError:
            pass  # Tk 8.6 has no TouchpadScroll event: touchpads send MouseWheel instead

    def _on_resize(self, event):
        """Fit as many posters per row as the visible width allows."""
        columns = max(1, event.width // (POSTER_W + 18)) # posters + border + gap
        if columns != self.columns:
            self.columns = columns
            self.show_posters()

    def _scroll_pixels(self, amount):
        """Scroll the posters by `amount` pixels (keeps the fractions between events)."""
        self._scroll_rest += amount
        step = int(self._scroll_rest)
        if step:
            self._scroll_rest -= step
            self.canvas.yview_scroll(step, "units")

    def _on_mousewheel(self, event):
        # One wheel notch = delta 120 on Windows (1 on macOS); touchpads send smaller deltas
        notches = event.delta / 120 if sys.platform == "win32" else event.delta
        self._scroll_pixels(-notches * WHEEL_STEP)

    def _on_touchpad(self, event):
        # Tk 9 packs both directions in delta: high 16 bits = x, low 16 bits = y (signed)
        dy = event.delta & 0xFFFF
        if dy >= 0x8000:
            dy -= 0x10000
        self._scroll_pixels(-dy)

    # ---------- Data ----------
    def refresh(self, keep_id=None):

        """Reload titles from the database and redraw everything."""
        self.titles = database.get_titles()
        keep_id = keep_id if keep_id is not None else (self.selected.title_id if self.selected else None)
        self.selected = next((t for t in self.titles if t.title_id == keep_id), None)
        if self.selected is None and self.titles:
            self.selected = self.titles[0]
        self.genre_box["values"] = ["All genres"] + sorted({t.genre for t in self.titles if t.genre})    
        self.show_posters()
        self.show_details()

    def set_filter(self, name):
        self.filter = name
        self.show_posters()

    def visible_titles(self, kind):
        text = self.search_var.get().strip().lower()
        genre, period, rating = self.genre_var.get(), self.year_var.get(), self.rating_var.get()
        result = []
        for t in self.titles:
            if t.kind != kind or text not in t.name.lower():
                continue
            if genre != "All genres" and t.genre != genre:
                continue
            if period == "Before 2000" and t.release_year >= 2000:
                continue
            if period[:4].isdigit() and not int(period[:4]) <= t.release_year < int(period[:4]) + 10:
                continue
            if rating != "All ratings" and t.average_rating() < int(rating[0]):
                continue
            result.append(t)
        return result
    
    # ---------- Posters ----------
    def show_posters(self):
        for label_name, label in self.nav_labels.items():
            label.config(fg=TEXT if label_name == self.filter else MUTED)
        for widget in self.grid_frame.winfo_children():
            widget.destroy()
        self.poster_widgets = {} # title_id => poster canvas
        sections = []
        if self.filter in ("HOME", "FILMS"):
            sections.append(("Films", self.visible_titles("film")))
        if self.filter in ("HOME", "TV SHOWS"):
            sections.append(("TV Shows", self.visible_titles("tv show")))
        row = 0
        for heading, items in sections:
            tk.Label(self.grid_frame, text=heading, bg=BG, fg=TEXT, font=font(14, "bold")).grid(row=row, column=0, columnspan=self.columns, sticky="w", pady=(4, 8))
            row += 1
            if not items:
                tk.Label(self.grid_frame, text="No title found.", bg=BG, fg=MUTED, font=font(10)).grid(row=row, column=0, columnspan=self.columns, sticky="w", pady=(0, 16))
                row += 1
            for i, title in enumerate(items):
                self._poster(title).grid(row=row + i // self.columns, column=i % self.columns, padx=(0, 12), pady=(0, 14))
            row += (len(items) + self.columns - 1) // self.columns
        self.canvas.yview_moveto(0)

    def _poster(self, title):

        is_selected = self.selected is not None and title.title_id == self.selected.title_id
        c = tk.Canvas(self.grid_frame, width=POSTER_W, height=POSTER_H, bg=BG, highlightthickness=3, highlightbackground=TEXT if is_selected else BG, cursor="hand2")
        image = load_poster(title.poster, POSTER_W, POSTER_H)
        if image:
            c.create_image(0, 0, image=image, anchor="nw")
        else:
            draw_gradient(c, POSTER_W, POSTER_H, *poster_colors(title.title_id))
        c.create_text(12, POSTER_H - 36, text=title.name, fill=TEXT, font=font(12, "bold"), anchor="sw", width=POSTER_W - 20)
        c.create_text(12, POSTER_H - 22, text=f"{title.release_year} • {title.genre}", fill=MUTED, font=font(8), anchor="w")
        if title.reviews:
            c.create_text(POSTER_W - 10, 14, text=stars(title.average_rating()), fill=GOLD, font=font(8), anchor="ne")
        c.bind("<Button-1>", lambda e, t=title: self.select(t))
        self.poster_widgets[title.title_id] = c
        return c
    
    def select(self, title):
        # Only move the white border: no redraw, so no flicker and no scroll jump
        old = self.poster_widgets.get(self.selected.title_id) if self.selected else None
        if old:
            old.config(highlightbackground=BG)
        self.selected = title
        new = self.poster_widgets.get(title.title_id)
        if new:
            new.config(highlightbackground=TEXT)
        self.show_details()

    # ---------- Details panel ----------
    def show_details(self):
        
        for widget in self.details.winfo_children():
            widget.destroy()
        t = self.selected
        
        if t is None:
            tk.Label(self.details, text="No title yet.\nClick + ADD TITLE.", bg=PANEL, fg=MUTED, font=font(11)).pack(expand=True)
            return
        thumbnail = load_thumbnail(t.poster, THUMB_W, THUMB_H)
        if thumbnail:
            # Whole poster on the left, blurred copy of it as background, text on the right
            hero = tk.Canvas(self.details, width=340, height=HERO_H, highlightthickness=0, bg=PANEL)
            hero.pack()
            backdrop = load_backdrop(t.poster, 340, HERO_H, fade_to=PANEL)
            if backdrop:
                hero.create_image(0, 0, image=backdrop, anchor="nw")
            hero.create_image(20, 18, image=thumbnail, anchor="nw")
            text_x, text_w = 20 + THUMB_W + 14, 340 - (20 + THUMB_W + 14) - 16
            name = hero.create_text(text_x, 24, text=t.name, fill=TEXT, font=font(15, "bold"), anchor="nw", width=text_w)
            hero.create_text(text_x, hero.bbox(name)[3] + 10, text=t.summary(), fill=MUTED, font=font(8, "bold"), anchor="nw", width=text_w)
        else:
            # No picture available: color gradient as before
            hero = tk.Canvas(self.details, width=340, height=150, highlightthickness=0, bg=PANEL)
            hero.pack()
            draw_gradient(hero, 340, 150, poster_colors(t.title_id)[0], PANEL)
            hero.create_text(20, 66, text=t.name, fill=TEXT, font=font(19, "bold"), anchor="w", width=300)
            hero.create_text(20, 112, text=t.summary(), fill=MUTED, font=font(8, "bold"), anchor="w")
        rating = f"{stars(t.average_rating())}   {t.average_rating()} / 5" if t.reviews else "No rating yet"
        tk.Label(self.details, text=rating, bg=PANEL, fg=GOLD, font=font(11)).pack(anchor="w", padx=20, pady=(4, 2))
        
        if isinstance(t, TVShow):
            tk.Label(self.details, text=f"{len(t.seasons)} seasons  •  {t.episode_count()} episodes", bg=PANEL, fg=MUTED, font=font(9)).pack(anchor="w", padx=20)
        buttons = tk.Frame(self.details, bg=PANEL)
        buttons.pack(fill="x", padx=20, pady=(10, 0))
        tk.Button(buttons, text="▶  PLAY", command=self.play_trailer, bg=TEXT, fg=BG, relief="flat", font=font(9, "bold"), padx=16, pady=5, cursor="hand2").pack(side="left")
        tk.Button(buttons, text="DELETE", command=self.delete_selected, bg=PANEL, fg=TEXT, activebackground=CARD, relief="solid", bd=1, font=font(9, "bold"), padx=12, pady=4, cursor="hand2").pack(side="left", padx=8)
        # Add a review
        tk.Label(self.details, text="ADD A REVIEW", bg=PANEL, fg=MUTED, font=font(8, "bold") ).pack(anchor="w", padx=20, pady=(18, 4))
        form = tk.Frame(self.details, bg=PANEL)
        form.pack(fill="x", padx=20)
        self.rating_box = ttk.Combobox(form, values=["5", "4", "3", "2", "1"], width=3, state="readonly", style="Dark.TCombobox")
        self.rating_box.set("5")
        self.rating_box.pack(side="left")
        tk.Button(form, text="POST", command=self.post_review, bg=BLUE, fg=TEXT, relief="flat", font=font(9, "bold"), padx=10, pady=4, cursor="hand2").pack(side="right")
        self.review_entry = ttk.Entry(form, style="Dark.TEntry", width=10)
        self.review_entry.pack(side="left", fill="x", expand=True, padx=6)
        self.review_entry.bind("<Return>", lambda e: self.post_review())
        # Review list (latest first)
        tk.Label(self.details, text=f"REVIEWS ({len(t.reviews)})", bg=PANEL, fg=MUTED, font=font(8, "bold")).pack(anchor="w", padx=20, pady=(16, 4))
        
        for review in t.reviews[:4]:
            card = tk.Frame(self.details, bg=CARD)
            card.pack(fill="x", padx=20, pady=3)
            tk.Label(card, text=f"{review.stars()}   {review.author}", bg=CARD, fg=GOLD, font=font(8) ).pack(anchor="w", padx=10, pady=(6, 0))
            tk.Label(card, text=review.text, bg=CARD, fg=TEXT, font=font(9), wraplength=270, justify="left" ).pack(anchor="w", padx=10, pady=(1, 6))
            if review.author == self.username:  # only the author can delete their review
                tk.Button(card, text="✕", command=lambda r=review: self.delete_review(r), bg=CARD, fg=MUTED, activebackground=CARD, relief="flat", font=font(8), cursor="hand2").place(relx=1, x=-6, y=4, anchor="ne")

    # ---------- Actions ----------
    def delete_review(self, review):
        if messagebox.askyesno("Delete review", "Delete this review?", parent=self.winfo_toplevel()):
            database.delete_review(review.review_id)
            self.refresh(keep_id=self.selected.title_id)

    def open_add_dialog(self):
        AddTitleDialog(self.winfo_toplevel(), on_saved=self.after_add)

    def after_add(self):
        titles = database.get_titles()
        self.refresh(keep_id=titles[-1].title_id if titles else None)

    def delete_selected(self):
        t = self.selected

        if t and messagebox.askyesno("Delete title", f"Delete \"{t.name}\" and all its reviews?", parent=self.winfo_toplevel()):
            database.delete_title(t.title_id)
            self.selected = None
            self.refresh()

    def post_review(self):
        text = self.review_entry.get().strip()

        if not text:
            messagebox.showwarning("Empty review", "Please write something first.", parent=self.winfo_toplevel())
            return
        database.add_review(self.selected.title_id, int(self.rating_box.get()), text, self.username)
        self.refresh(keep_id=self.selected.title_id)

    def play_trailer(self):

        """Open the trailer with the computer's default video player."""
        path = database.find_trailer(self.selected)
        if not path:
            messagebox.showinfo("No trailer", f"No video found.\nPut a file named {database.slugify(self.selected.name)}.mp4 in the videos folder.", parent=self.winfo_toplevel())
            return
        
        if sys.platform == "win32":
            os.startfile(path)

        elif sys.platform == "darwin":
            subprocess.Popen(["open", path])
        else:
            subprocess.Popen(["xdg-open", path])