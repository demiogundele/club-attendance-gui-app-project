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
from PIL import Image, ImageTk
from app_theme import COLORS, FONTS
from database import ClubMeetsDatabase
from attendance_page import MemberAttendancePage, ExecutiveAttendancePage
from member_events import MemberEventsPage
from execevents import ExecEventsPage
from roster import RosterPage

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

        self.bg_img = Image.open("uoft.jpg")
        self.bg_pic = None

        self.bg_label = tk.Label(self, bd=0)
        self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)

        self.bind("<Configure>", self.resize_bg_image)

        # Database connection
        self.db = ClubMeetsDatabase()

        self.current_user = None
        self.current_page = None

        # Home page and Login page frame
        self.main_frame = tk.Frame(self, bg=COLORS["bg"])
        self.main_frame.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(
            self.main_frame,
            text="Welcome to",
            font=FONTS["subtitle"],
            fg=COLORS["subtitle"],
            bg=COLORS["bg"],
        ). pack(pady=(40, 5), padx=40)
        tk.Label(
            self.main_frame,
            text="Club Meets",
            font=FONTS["page_header"],
            bg=COLORS["bg"],
            fg=COLORS["page_header"],
        ).pack(pady=(0, 20), padx=40)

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
            fg=COLORS["fg"],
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
        self.main_frame.place_forget() # hides the login screen

        if user["role"].lower() == "executive":
            self.current_page = ExecutivesPage(parent=self, controller=self)
        else:
            self.current_page = MembersPage(parent=self, controller=self)

        self.current_page.place(relx=0.5, rely=0.5, anchor="center")

    def show_member_attendance(self):
        """Display member attendance page."""
        if self.current_page:
            self.current_page.destroy()

        self.current_page = MemberAttendancePage(parent=self, controller=self)

        self.current_page.place(relx=0.5, rely=0.5, anchor="center")

    def show_member_event(self):
        """Display member events page."""
        if self.current_page:
            self.current_page.destroy()

        self.current_page = MemberEventsPage(parent=self, controller=self)

        self.current_page.place(relx=0.5, rely=0.5, anchor="center")

    def show_exec_attendance(self):
        """Display executive attendance page."""
        if self.current_page:
            self.current_page.destroy()

        self.current_page = ExecutiveAttendancePage(parent=self, controller=self)

        self.current_page.place(relx=0.5, rely=0.5, anchor="center")

    def show_dashboard(self):
        """Display dashboard according to role."""
        if self.current_page:
            self.current_page.destroy()

        if self.current_user["role"].lower() == "executive":
            self.current_page = ExecutivesPage(parent=self, controller=self)
        else:
            self.current_page = MembersPage(parent=self, controller=self)

        self.current_page.place(relx=0.5, rely=0.5, anchor="center")

    def show_exec_events(self):
        """Display executive events management page."""
        if self.current_page:
            self.current_page.destroy()

        self.current_page = ExecEventsPage(parent=self, controller=self)

        self.current_page.place(relx=0.5, rely=0.5, anchor="center")

    def show_roster_page(self):
        """Display club roster management page."""
        if self.current_page:
            self.current_page.destroy()

        self.current_page = RosterPage(parent=self, controller=self)

        self.current_page.place(relx=0.5, rely=0.5, anchor="center")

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

        self.main_frame.place(relx=0.5, rely=0.5, anchor="center")

    def resize_bg_image(self, size):
        """
        This method resizes the background image whenever the size of the window changes.
        """
        if size.widget != self or size.width <= 1 or size.height <= 1:
            return
        # calling resize method on the current image object, then applied the Lanczos resampling filter to calculate
        # the new pixel colours for the new generated resized image
        resized_img = self.bg_img.resize((size.width, size.height), Image.Resampling.LANCZOS)
        self.bg_pic = ImageTk.PhotoImage(resized_img)
        self.bg_label.config(image=self.bg_pic)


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
            font=FONTS["title"],
            bg=COLORS["bg"],
            fg=COLORS["text"],
            wraplength=700,
            justify="center",
        ).pack(pady=30, padx=20)

        tk.Button(self, text="View Upcoming Events & RSVP", font=FONTS["body"], width=30, command=controller.show_member_event).pack(pady=10)
        tk.Button(self, text="My Personal Attendance", font=FONTS["body"], width=30, command=controller.show_member_attendance).pack(pady=10)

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
            font=FONTS["title"],
            bg=COLORS["bg"],
            fg=COLORS["text"],
            wraplength=700,
            justify="center",
        ).pack(pady=30, padx=20)

        tk.Button(self, text="Manage Events", font=FONTS["body"], width=30, command=controller.show_exec_events).pack(pady=10)
        tk.Button(self, text="Manage Attendance", font=FONTS["body"], width=30, command=controller.show_exec_attendance).pack(pady=10)
        tk.Button(self, text="Manage Club Roster", font=FONTS["body"], width=30, command=controller.show_roster_page).pack(pady=10)

        tk.Button(
            self,
            text="Logout",
            font=FONTS["button"],
            command=controller.logout,
        ).pack(pady=20)


if __name__ == "__main__":
    ClubMeetsHome().mainloop()
