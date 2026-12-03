"""
Delilah Nguyen - Personal Attendance Page

Members have access to their own personal attendance page where they can track their attendance
at the events throughout the semester. The page features a dashboard displaying recent events and
their attendance status.
"""

import tkinter as tk
from tkinter import ttk

from app_theme import COLORS, FONTS
from models import ROLE_MEMBER, ROLE_EXECUTIVE

def display_attendance(db, member_id, table, summary_label):
    """Calculate attendance stats and display attendance records."""

    records = db.get_attendance_history(member_id)

    # Calculate attendance statistics
    total = len(records)
    attended = 0
    absent = 0

    for record in records:
        if record[2] == "present":
            attended += 1
        elif record[2] == "absent":
            absent += 1

    if total > 0:
        percentage = attended / total * 100
    else:
        percentage = 0

    summary_label.config(text=(
        f"Events Attended: {attended}   "
        f"Absent Attendance: {absent}   "
        f"Total Attendance: {percentage:.1f}   "
    ))

    #Clear old records
    for item in table.get_children():
        table.delete(item)

    # Display attendance history
    for event_name, event_date, status in records:
        table.insert("", "end", values=(event_name, event_date, status.title()))

class MemberAttendancePage(tk.Frame):
    """Display a member's personal attendance record."""

    def __init__(self, parent, controller):
        super().__init__(parent, bg=COLORS["bg"])

        self.controller = controller
        self.db = controller.db
        self.member_id = controller.current_user["id"]

        self.create_widgets()
        self.load_attendance()

    def create_widgets(self):
        """Create the member interface"""

        tk.Label(self,
                 text="My Attendance",
                 font=FONTS["page_header"],
                 bg=COLORS["bg"],
                 fg=COLORS["text"]).pack(pady=20)

        tk.Label(self,
                 text="View your attendance history",
                 font=FONTS["body"],
                 bg=COLORS["bg"],
                 fg=COLORS["text"]).pack(pady=5)

        self.summary_label = tk.Label(self,
                                      text="",
                                      font=FONTS["body"],
                                      bg=COLORS["bg"],
                                      fg=COLORS["text"])
        self.summary_label.pack(pady=20)

        tk.Label(self,
                 text="Attendance History",
                 font=FONTS["subtitle"],
                 bg=COLORS["bg"],
                 fg=COLORS["text"]).pack(pady=10)

        self.table = ttk.Treeview(self,
                                  columns=("Events", "Date", "Status"),
                                  show="headings",
                                  height=10)

        self.table.heading("Event", text="Event Name")
        self.table.heading("Date", text="Date")
        self.table.heading("Status", text="Attendance Status")

        self.table.column("Event", width=250)
        self.table.column("Date", width=150)
        self.table.column("Status", width=150)

        self.table.pack(fill="both",
                        expand=True,
                        padx=30,
                        pady=10)

        tk.Button(self,
                  text="Refresh",
                  font=FONTS["button"],
                  command=self.load_attendance).pack(pady=10)

        tk.Button(self,
                  text="Back to Dashboard",
                  font=FONTS["button"],
                  command=self.controller.show_dashboard).pack(pady=10)

    def load_attendance(self):
        """Load the logged in member's attendance record."""

        display_attendance(self.db,
                           self.member_id,
                           self.table,
                           self.summary_label)

class ExecutiveAttendancePage(tk.Frame):
    """Allow executives to review all members' attendance records."""

    def __init__(self, parent, controller):
        super().__init__(parent, bg=COLORS["bg"])

        self.controller = controller
        self.db = controller.db

        if controller.current_user["role"] != ROLE_EXECUTIVE:
            print("Executive access required.")

        self.create_widgets()
        self.load_member()

    def create_widgets(self):
        """Create the executive interface."""

        tk.Label(self,
                 text="Member Attendance",
                 font=FONTS["page_header"],
                 bg=COLORS["bg"],
                 fg=COLORS["text"]).pack(pady=20)

        tk.Label(self,
                 text="Select a member to review their attendance",
                 font=FONTS["body"],
                 bg=COLORS["bg"],
                 fg=COLORS["text"]).pack(pady=5)

        tk.Label(self,
                 text="Select Member:",
                 font=FONTS["label"],
                 bg=COLORS["bg"],
                 fg=COLORS["text"]).pack(pady=10)

        self.member_dropdown = ttk.Combobox(self,
                                            state="readonly",
                                            width=35)
        self.member_dropdown.pack(pady=5)

        self.member_dropdown.bind("<<ComboboxSelected>>",
                                  self.show_attendance)

        self.summary_label = tk.Label(self,
                                      text="Select a member to view their records.",
                                      font=FONTS["body"],
                                      bg=COLORS["bg"],
                                      fg=COLORS["text"])
        self.summary_label.pack(pady=20)

        tk.Label(self,
                 text="Attendance History",
                 font=FONTS["subtitle"],
                 bg=COLORS["bg"],
                 fg=COLORS["text"]).pack(pady=10)

        self.table = ttk.Treeview(self,
                                  columns=("Events", "Date", "Status"),
                                  show="headings",
                                  height=10)

        self.table.heading("Event", text="Event Name")
        self.table.heading("Date", text="Date")
        self.table.heading("Status", text="Attendance Status")

        self.table.column("Event", width=250)
        self.table.column("Date", width=150)
        self.table.column("Status", width=150)

        self.table.pack(fill="both",
                        expand=True,
                        padx=30,
                        pady=10)

        tk.Button(self,
                  text="Back to Dashboard",
                  font=FONTS["button"],
                  command=self.controller.show_dashboard).pack(pady=15)

    def load_member(self):
        """Load all members into the dropdown."""

        members = self.db.get_all_members()

        self.member_ids = {}
        names = []

        for member in members:
            display_name = (f"{member.full_name} (@{member.username})")

            names.append(display_name)
            self.member_ids[display_name] = member.id

        self.member_dropdown["values"] = names

    def show_attendance(self, event=None):
        """Display attendance records for the selected member."""

        selected_name = self.member_dropdown.get()

        if not selected_name:
            return

        member_id = self.member_ids[selected_name]

        display_attendance(
            self.db,
            member_id,
            self.table,
            self.summary_label
        )



