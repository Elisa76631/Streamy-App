"""Pop-up window to add a film or TV show to the catalog."""
import datetime
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import database
from theme import BG, BLUE, MUTED, PANEL, TEXT, font, setup_styles

class AddTitleDialog(tk.Toplevel):

    def __init__(self, master, on_saved):

        super().__init__(master)
        self.on_saved = on_saved
        self.title("Add a title")
        self.configure(bg=PANEL, padx=28, pady=22)
        self.resizable(False, False)

        if master.winfo_viewable():

            self.transient(master)  # stays on top of the main window
        tk.Label(self, text="Add a title", bg=PANEL, fg=TEXT, font=font(16, "bold")).grid(row=0, column=0, columnspan=3, sticky="w", pady=(0, 14))
        self.name = self._field("Title", 1)
        tk.Label(self, text="Type", bg=PANEL, fg=MUTED, font=font(9, "bold")).grid(row=2, column=0, sticky="w", pady=5)
        self.kind = ttk.Combobox(self, values=["film", "tv show"], state="readonly", style="Dark.TCombobox", width=27)
        self.kind.set("film")
        self.kind.grid(row=2, column=1, columnspan=2, sticky="ew", pady=5)
        self.kind.bind("<<ComboboxSelected>>", self._update_extra_label)
        self.year = self._field("Year", 3)
        self.genre = self._field("Genre", 4)
        self.extra_label = tk.Label(self, text="Duration (min)", bg=PANEL, fg=MUTED, font=font(9, "bold"))
        self.extra_label.grid(row=5, column=0, sticky="w", pady=5)
        self.extra = ttk.Entry(self, style="Dark.TEntry", width=29)
        self.extra.grid(row=5, column=1, columnspan=2, sticky="ew", pady=5)
        tk.Label(self, text="Trailer", bg=PANEL, fg=MUTED, font=font(9, "bold")).grid(row=6, column=0, sticky="w", pady=5)
        self.trailer = ttk.Entry(self, style="Dark.TEntry", width=20)
        self.trailer.grid(row=6, column=1, sticky="ew", pady=5)
        tk.Button(self, text="Browse…", command=self.browse, bg=BG, fg=TEXT, relief="flat", font=font(9), padx=8, cursor="hand2").grid(row=6, column=2, padx=(6, 0))
        tk.Label(self, text="Poster", bg=PANEL, fg=MUTED, font=font(9, "bold")).grid(row=7, column=0, sticky="w", pady=5)
        self.poster = ttk.Entry(self, style="Dark.TEntry", width=20)
        self.poster.grid(row=7, column=1, sticky="ew", pady=5)
        tk.Button(self, text="Browse…", command=self.browse_poster, bg=BG, fg=TEXT, relief="flat", font=font(9), padx=8, cursor="hand2").grid(row=7, column=2, padx=(6, 0))
        buttons = tk.Frame(self, bg=PANEL)
        buttons.grid(row=8, column=0, columnspan=3, sticky="e", pady=(18, 0))
        tk.Button(buttons, text="Cancel", command=self.destroy, bg=PANEL, fg=TEXT, relief="solid", bd=1, font=font(9, "bold"), padx=14, pady=4, cursor="hand2").pack(side="left", padx=8)
        tk.Button(buttons, text="SAVE", command=self.save, bg=BLUE, fg=TEXT, relief="flat", font=font(9, "bold"), padx=18, pady=5, cursor="hand2").pack(side="left")
        self.name.focus_set()
        self.grab_set()  # modal: blocks the main window until closed

    def _field(self, label, row):
    
        tk.Label(self, text=label, bg=PANEL, fg=MUTED, font=font(9, "bold")).grid(row=row, column=0, sticky="w", pady=5, padx=(0, 14)) 
        entry = ttk.Entry(self, style="Dark.TEntry", width=29)
        entry.grid(row=row, column=1, columnspan=2, sticky="ew", pady=5)
        return entry

    def _update_extra_label(self, event=None):
        self.extra_label.config(text="Duration (min)" if self.kind.get() == "film" else "Seasons")

    def browse(self):
        path = filedialog.askopenfilename(parent=self, title="Choose a trailer", filetypes=[("Videos", "*.mp4 *.mov *.avi *.mkv"), ("All files", "*.*")])
        if path:
            self.trailer.delete(0, "end")
            self.trailer.insert(0, path)

    def browse_poster(self):
            path = filedialog.askopenfilename(parent=self, title="Choose a poster image", filetypes=[("Images", "*.jpg *.jpeg *.png *.webp"), ("All files", "*.*")])
            if path:
                self.poster.delete(0, "end")
                self.poster.insert(0, path)

    def save(self):
        name = self.name.get().strip()
        genre = self.genre.get().strip() or "Other"
        year, extra = self.year.get().strip(), self.extra.get().strip() or "0"
        current_year = datetime.date.today().year
        if not name:
            messagebox.showerror("Missing title", "Please enter a title.", parent=self)
            return
        if not year.isdigit() or not 1888 <= int(year) <= current_year + 5:
            messagebox.showerror("Invalid year", f"Please enter a year between 1888 and {current_year + 5}.", parent=self)
            return
        if not extra.isdigit():
            messagebox.showerror("Invalid number", "Duration / seasons must be a whole number.", parent=self)
            return
        kind = self.kind.get()
        database.add_title(name, kind, int(year), genre, duration=int(extra) if kind == "film" else 0, seasons=int(extra) if kind == "tv show" else 0,  trailer=self.trailer.get().strip(),
                           poster=self.poster.get().strip())
        self.destroy()
        self.on_saved()

if __name__ == "__main__":
    # Test the dialog on its own
    database.init_db()
    root = tk.Tk()
    root.withdraw()
    setup_styles(root)
    dialog = AddTitleDialog(root, lambda: (print("Title saved!"), 
    root.destroy()))
    dialog.protocol("WM_DELETE_WINDOW", root.destroy)
    root.mainloop()