"""Viewer login screen (sequence diagram from Lab 6: alt success / else failure)."""

import tkinter as tk
from tkinter import ttk
import database
from theme import BG, BLUE, CARD, MUTED, PANEL, RED, TEXT, font, setup_styles

class LoginWindow(tk.Toplevel):

    def __init__(self, master, on_success):
        super().__init__(master)
        self.on_success = on_success
        self.title("Streamy – Sign in")
        self.configure(bg=BG)
        self.geometry("420x480")
        self.resizable(False, False)
        self.protocol("WM_DELETE_WINDOW", master.destroy)  # closing login quits the app

        box = tk.Frame(self, bg=PANEL, padx=36, pady=30)
        box.place(relx=0.5, rely=0.5, anchor="center")

        logo = tk.Frame(box, bg=PANEL)
        logo.pack(pady=(0, 6))
        tk.Label(logo, text="streamy", bg=PANEL, fg=TEXT, font=font(26, "bold", "italic")).pack(side="left")
        tk.Label(logo, text="+", bg=PANEL, fg=BLUE, font=font(26, "bold")).pack(side="left")
        tk.Label(box, text="Sign in to your account", bg=PANEL, fg=MUTED, font=font(10)).pack(pady=(0, 20))
        tk.Label(box, text="USERNAME", bg=PANEL, fg=MUTED, font=font(8, "bold")).pack(anchor="w")
        self.username = ttk.Entry(box, style="Dark.TEntry", width=30)
        self.username.pack(fill="x", pady=(2, 12))
        tk.Label(box, text="PASSWORD", bg=PANEL, fg=MUTED, font=font(8, "bold")).pack(anchor="w")
        self.password = ttk.Entry(box, style="Dark.TEntry", width=30, show="•")
        self.password.pack(fill="x", pady=(2, 6))
        self.error = tk.Label(box, text="", bg=PANEL, fg=RED, font=font(9))
        self.error.pack(anchor="w", pady=(0, 8))
        tk.Button(box, text="SIGN IN", command=self.submit, bg=BLUE, fg=TEXT, activebackground="#0483ee", activeforeground=TEXT, relief="flat", font=font(10, "bold"), pady=8, cursor="hand2").pack(fill="x")
        tk.Button(box, text="CREATE ACCOUNT", command=self.create_account, bg=PANEL, fg=TEXT, relief="solid", bd=1, font=font(9, "bold"), pady=6, cursor="hand2").pack(fill="x", pady=(8, 0))
        tk.Label(box, text="Demo account: viewer / streamy123", bg=PANEL, fg=MUTED, font=font(8)).pack(pady=(14, 0))
        self.bind("<Return>", lambda event: self.submit())
        self.username.focus_set()

    def submit(self):
        username = self.username.get().strip()
        password = self.password.get()
        if not username or not password:
            self.error.config(text="Please fill in both fields.")
        elif database.check_login(username, password):   # alt: valid credentials
            self.destroy()
            self.on_success(username)
        else:                                             # else: autentication failure
            self.error.config(text="Invalid username or password.")
            self.password.delete(0, "end")


    def create_account(self):
        username, password = self.username.get().strip(), self.password.get()
        error = database.create_user(username, password)
        if error:
            self.error.config(text=error)
        else:
            self.destroy()
            self.on_success(username)

if __name__ == "__main__":
    # Test the login screen on its own
    database.init_db()
    root = tk.Tk()
    root.withdraw()
    setup_styles(root)

    def welcome(user):
        print(f"Login successful: {user}")
        root.destroy()
    LoginWindow(root, welcome)
    root.mainloop()