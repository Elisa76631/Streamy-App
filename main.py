"""Streamy desktop application – entry point."""
import tkinter as tk
from tkinter import messagebox
import database
from catalog import CatalogWindow
from login import LoginWindow
from theme import BG, setup_styles

def main():

    database.init_db()
    root = tk.Tk()
    root.title("Streamy")
    root.geometry("1300x780")
    root.minsize(1300, 700)
    root.configure(bg=BG)
    setup_styles(root)
    root.withdraw()  # hidden until the viewer signs in

    def open_catalog(username):

        catalog = CatalogWindow(root, username)
        catalog.pack(fill="both", expand=True)
        build_menu(root, catalog)
        root.title(f"Streamy – signed in as {username}")
        root.deiconify()
    LoginWindow(root, on_success=open_catalog)
    root.mainloop()

def build_menu(root, catalog):

    menubar = tk.Menu(root)
    file_menu = tk.Menu(menubar, tearoff=0)
    file_menu.add_command(label="Add title…", accelerator="Ctrl+N", command=catalog.open_add_dialog)
    file_menu.add_command(label="Refresh", accelerator="F5", command=catalog.refresh)
    file_menu.add_separator()
    file_menu.add_command(label="Quit", accelerator="Ctrl+Q", command=root.destroy)
    menubar.add_cascade(label="File", menu=file_menu)
    view_menu = tk.Menu(menubar, tearoff=0)

    for name in ("HOME", "FILMS", "TV SHOWS"):
        view_menu.add_command(label=name.title(), command=lambda n=name: 
    catalog.set_filter(n))
    menubar.add_cascade(label="View", menu=view_menu)
    help_menu = tk.Menu(menubar, tearoff=0)
    help_menu.add_command(label="About Streamy", command=lambda: 
    messagebox.showinfo("About Streamy", "Streamy 1.0\nSoftware Technology project (GEIAL314B2a)\n" "Python • Tkinter • SQLite"))
    menubar.add_cascade(label="Help", menu=help_menu)
    root.config(menu=menubar)
    root.bind("<Control-n>", lambda e: catalog.open_add_dialog())
    root.bind("<Control-q>", lambda e: root.destroy())
    root.bind("<F5>", lambda e: catalog.refresh())

if __name__ == "__main__":
    main()