"""
# Demi -  Login page (re-routes differently for members vs executives) - goes to separate page with buttons/sections
for different actions if you are member or executive

Club Meets will have a login page where users can sign in using their account credentials. The application will
distinguish between two types of users: club executives and regular members. Based on the user’s role, they will
be directed to an interface with different permissions. Executives will have access to administrative features.
This includes viewing attendance records for all members and reviewing overall club participation. Members will
have access to their personal attendance records, allowing them to see which events they have attended and track
their participation. This role-based login system will ensure that users can only access features that are relevant
to their responsibilities.
"""

"""
Sources: 
https://medium.com/@moinahmedbgbn/a-basic-login-system-with-python-746a64dc88d6
"""

import tkinter as tk
from app_theme import COLORS, FONTS
from database import ClubMeetsDatabase

class ClubMeetsHome(tk.Tk):
    """
    Club Meets home page and login page.
    """
    def __init__(self):
        super().__init__()
        self.title("Club Meets")
        self.geometry("800x600")
        self.resizable(True, True)
        self.configure(bg=COLORS["bg"])

        # Database connection
        self.db = ClubMeetsDatabase()

        self.current_user = None
        self.current_page = None

        # Home page and Login page frame
        self.main_frame = tk.Frame(self, bg=COLORS["bg"])
        self.main_frame.pack(fill="both", expand=True)

        tk.Label(
            self.main_frame,
            text="Welcome to",
            font=FONTS["subtitle"],
            fg=COLORS["subtitle"],
            bg=COLORS["bg"],
        ). pack(pady=(40, 5))
        tk.Label(
            self.main_frame,
            text="Club Meets",
            font=FONTS["page_header"],
            bg=COLORS["bg"],
            fg=COLORS["page_header"],
        ).pack(pady=(0, 20))

        fields = ["Username", "Password"]
        self.entries = {}

        for field in fields:
            tk.Label(
                self.main_frame,
                text=field,
                font=FONTS["label"],
                bg=COLORS["bg"],
                fg=COLORS["text"],
            ).pack(pady=(10, 2))
            hide = "*" if field == "Password" else ""
            user_entry = tk.Entry(self.main_frame, show=hide, font=FONTS["body"])
            user_entry.pack(pady=5)
            self.entries[field] = user_entry

        # Error message for when invalid username or password - it is hidden until an error occurs
        self.error_message = tk.Label(
            self.main_frame,
            text = "",
            font=FONTS["error"],
            bg=COLORS["bg"],
            fg=COLORS["error"],
        )
        self.error_message.pack(pady=10)

        tk.Button(
            self.main_frame,
            text="Login",
            font=FONTS["button"],
            bg=COLORS["primary"],
            fg=COLORS["text"],
            width=10,
            command=self.login,
        ).pack(pady=10)

    def login(self):
        """
        Checks if fields are valid, checks using the database, and opens the page depending
        on the user's role.
        """
        username = self.entries["Username"].get().strip()
        password = self.entries["Password"].get().strip()

        # when an empty field, ask the user to enter both username and password
        if not username or not password:
            self.error_message.config(text=f"Please enter both a username and password.")
            return

        # checking the database
        user = self.db.login(username, password)
        if user is None:
            self.error_message.config(text=f"Username or Password is incorrect.")
            return

        self.current_user = user
        self.main_frame.pack_forget() # hides the login screen

        if user["role"] == "executive":
            self.current_page = ExecutivesPage(parent=self, controller=self)
        else:
            self.current_page = MembersPage(parent=self, controller=self)

        self.current_page.pack(fill="both", expand=True)

    def logout(self):
        """
        Returns to Club Meets Home/Login page and clears fields.
        """
        if self.current_page:
            self.current_page.destroy()
            self.current_page = None

        self.current_user = None

        for user_entry in self.entries.values():
            user_entry.delete(0, tk.END)
        self.error_message.config(text="")

        self.main_frame.pack(fill="both", expand=True)


class MembersPage(tk.Frame):
    """
    Members home page for all member actions.
    """
    def __init__(self, parent, controller):
        super().__init__(parent, bg=COLORS["bg"])
        self.controller = controller

        tk.Label(
            self,
            text=f"Welcome to Club Meets Members Home, {controller.current_user['username']}",
            font=FONTS["page_header"],
            bg=COLORS["bg"],
            fg=COLORS["text"],
            wraplength=700,
            justify="center",
        ).pack(pady=30, padx=20)

        tk.Button(self, text="View Upcoming Events & RSVP", font=FONTS["body"], width=30).pack(pady=10)
        tk.Button(self, text="My Personal Attendance", font=FONTS["body"], width=30).pack(pady=10)

        tk.Button(
            self,
            text="Logout",
            font=FONTS["button"],
            command=controller.logout,
        ).pack(pady=20)


class ExecutivesPage(tk.Frame):
    """
    Executives home page for all executive actions.
    """
    def __init__(self, parent, controller):
        super().__init__(parent, bg=COLORS["bg"])
        self.controller = controller

        tk.Label(
            self,
            text=f"Welcome to Club Meets Executive Home, {controller.current_user['username']}",
            font=FONTS["page_header"],
            bg=COLORS["bg"],
            fg=COLORS["text"],
            wraplength=700,
            justify="center",
        ).pack(pady=30, padx=20)

        tk.Button(self, text="Manage Events & Attendance", font=FONTS["body"], width=30).pack(pady=10)
        tk.Button(self, text="Manage Club Roster", font=FONTS["body"], width=30).pack(pady=10)

        tk.Button(
            self,
            text="Logout",
            font=FONTS["button"],
            command=controller.logout,
        ).pack(pady=20)



if __name__ == "__main__":
    ClubMeetsHome().mainloop()

