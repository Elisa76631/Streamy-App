"""Viewer login screen (sequence diagram from Lab 6: alt success / else failure)
and account creation screen."""

import re
import tkinter as tk
from tkinter import ttk
import database
from theme import BG, BLUE, CARD, MUTED, PANEL, RED, TEXT, font, setup_styles

GREEN = "#46a758"  # success message
USERNAME_RULE = re.compile(r"[A-Za-z0-9_]{3,20}")


def _logo(parent):
    logo = tk.Frame(parent, bg=PANEL)
    logo.pack(pady=(0, 6))
    tk.Label(logo, text="streamy", bg=PANEL, fg=TEXT, font=font(26, "bold", "italic")).pack(side="left")
    tk.Label(logo, text="+", bg=PANEL, fg=BLUE, font=font(26, "bold")).pack(side="left")


def _field(parent, label, secret=False):
    tk.Label(parent, text=label, bg=PANEL, fg=MUTED, font=font(8, "bold")).pack(anchor="w")
    entry = ttk.Entry(parent, style="Dark.TEntry", width=30, show="•" if secret else "")
    entry.pack(fill="x", pady=(2, 12))
    return entry


def _link_row(parent, question, link_text, command):
    """'Question?  Link' line at the bottom of the form (the link is clickable)."""
    row = tk.Frame(parent, bg=PANEL)
    row.pack(pady=(14, 0))
    tk.Label(row, text=question, bg=PANEL, fg=MUTED, font=font(9)).pack(side="left")
    link = tk.Label(row, text=link_text, bg=PANEL, fg=BLUE, font=font(9, "bold"), cursor="hand2")
    link.pack(side="left", padx=(6, 0))
    link.bind("<Button-1>", lambda e: command())


def _primary_button(parent, text, command):
    tk.Button(parent, text=text, command=command, bg=BLUE, fg=TEXT, activebackground="#0483ee", activeforeground=TEXT,
              relief="flat", font=font(10, "bold"), pady=8, cursor="hand2").pack(fill="x")


class LoginWindow(tk.Toplevel):

    def __init__(self, master, on_success):
        super().__init__(master)
        self.master_window = master
        self.on_success = on_success
        self.title("Streamy – Sign in")
        self.configure(bg=BG)
        self.geometry("420x480")
        self.resizable(False, False)
        self.protocol("WM_DELETE_WINDOW", master.destroy)  # closing login quits the app

        box = tk.Frame(self, bg=PANEL, padx=36, pady=30)
        box.place(relx=0.5, rely=0.5, anchor="center")
        _logo(box)
        tk.Label(box, text="Sign in to your account", bg=PANEL, fg=MUTED, font=font(10)).pack(pady=(0, 20))
        self.username = _field(box, "USERNAME")
        self.password = _field(box, "PASSWORD", secret=True)
        self.password.pack_configure(pady=(2, 6))
        self.message = tk.Label(box, text="", bg=PANEL, fg=RED, font=font(9))
        self.message.pack(anchor="w", pady=(0, 8))
        _primary_button(box, "SIGN IN", self.submit)
        _link_row(box, "New to Streamy?", "Create an account", self.open_signup)
        tk.Label(box, text="Demo account: viewer / streamy123", bg=PANEL, fg=MUTED, font=font(8)).pack(pady=(14, 0))
        self.bind("<Return>", lambda event: self.submit())
        self.username.focus_set()

    def show_message(self, text, color=RED):
        self.message.config(text=text, fg=color)

    def submit(self):
        username = self.username.get().strip()
        password = self.password.get()
        if not username or not password:
            self.show_message("Please fill in both fields.")
        elif database.check_login(username, password):   # alt: valid credentials
            self.destroy()
            self.on_success(username)
        else:                                             # else: authentication failure
            self.show_message("Invalid username or password.")
            self.password.delete(0, "end")

    # ---------- Account creation ----------
    def open_signup(self):
        self.withdraw()
        SignupWindow(self.master_window, on_created=self.account_created, on_back=self.back_from_signup)

    def back_from_signup(self):
        self.deiconify()
        self.show_message("")
        self.username.focus_set()

    def account_created(self, username):
        """Back to the sign-in screen with the new username already filled in."""
        self.deiconify()
        self.username.delete(0, "end")
        self.username.insert(0, username)
        self.password.delete(0, "end")
        self.show_message("Account created! You can now sign in.", GREEN)
        self.password.focus_set()


class SignupWindow(tk.Toplevel):

    def __init__(self, master, on_created, on_back):
        super().__init__(master)
        self.on_created = on_created
        self.on_back = on_back
        self.title("Streamy – Create an account")
        self.configure(bg=BG)
        self.geometry("420x620")
        self.resizable(False, False)
        self.protocol("WM_DELETE_WINDOW", self.back)  # closing it goes back to sign in

        box = tk.Frame(self, bg=PANEL, padx=36, pady=30)
        box.place(relx=0.5, rely=0.5, anchor="center")
        _logo(box)
        tk.Label(box, text="Create your account", bg=PANEL, fg=MUTED, font=font(10)).pack(pady=(0, 20))
        self.username = _field(box, "USERNAME")
        self.password = _field(box, "PASSWORD", secret=True)
        self.confirm = _field(box, "CONFIRM PASSWORD", secret=True)
        self.confirm.pack_configure(pady=(2, 8))
        tk.Label(box, text="• Username: 3 to 20 letters, digits or _\n• Password: at least 6 characters, including a digit",
                 bg=PANEL, fg=MUTED, font=font(8), justify="left").pack(anchor="w")
        self.show_var = tk.BooleanVar(value=False)
        tk.Checkbutton(box, text="Show passwords", variable=self.show_var, command=self.toggle_passwords,
                       bg=PANEL, fg=MUTED, activebackground=PANEL, activeforeground=TEXT, selectcolor=CARD,
                       font=font(8), bd=0, highlightthickness=0, cursor="hand2").pack(anchor="w", pady=(6, 0))
        self.error = tk.Label(box, text="", bg=PANEL, fg=RED, font=font(9), wraplength=300, justify="left")
        self.error.pack(anchor="w", pady=(4, 8))
        _primary_button(box, "CREATE ACCOUNT", self.submit)
        _link_row(box, "Already have an account?", "Sign in", self.back)
        self.bind("<Return>", lambda event: self.submit())
        self.username.focus_set()

    def toggle_passwords(self):
        char = "" if self.show_var.get() else "•"
        self.password.config(show=char)
        self.confirm.config(show=char)

    def validate(self, username, password, confirm):
        """Return an error message, or None if the form is valid."""
        if not USERNAME_RULE.fullmatch(username):
            return "Username: 3 to 20 letters, digits or _."
        if len(password) < 6 or not any(c.isdigit() for c in password):
            return "Password: at least 6 characters, including a digit."
        if password != confirm:
            return "The two passwords do not match."
        return None

    def submit(self):
        username = self.username.get().strip()
        password, confirm = self.password.get(), self.confirm.get()
        error = self.validate(username, password, confirm) or database.create_user(username, password)
        if error:
            self.error.config(text=error)
            return
        self.destroy()
        self.on_created(username)

    def back(self):
        self.destroy()
        self.on_back()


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
