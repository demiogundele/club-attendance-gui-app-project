"""
Members will have access to an events page where they can view upcoming events and RSVP to indicate 
whether they plan to attend. Members can select either “Going” or “Not Going” for each event. 
Their responses will be saved to the database and updated accordingly.
"""

# Kiana - Members events page (RSVP, “Going” / “Not Going”)

import tkinter as tk
from tkinter import ttk, messagebox
from app_theme import COLORS, FONTS


class MemberEventsPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=COLORS["bg"])

        self.controller = controller
        self.db = controller.db
        self.member_id = controller.current_user["id"]
        self.selected_event_id = None

        self.create_page()
        self.load_events()

    def create_page(self):
        top = tk.Frame(self, bg=COLORS["bg"])
        top.pack(fill="x", padx=20, pady=15)

        tk.Button(
            top,
            text="< Back",
            font=FONTS["body"],
            command=self.go_back
        ).pack(side="left")

        tk.Label(
            self,
            text="Upcoming Events",
            font=FONTS["page_header"],
            bg=COLORS["bg"],
            fg=COLORS["page_header"]
        ).pack(pady=10)

        tk.Label(
            self,
            text="Select an event and let us know if you are attending!",
            font=FONTS["subtitle"],
            bg=COLORS["bg"],
            fg=COLORS["subtitle"]
        ).pack(pady=5)

        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Treeview",
            background=COLORS["main"],
            fieldbackground=COLORS["main"],
            foreground=COLORS["text"],
            rowheight=35,
            font=FONTS["body"]
        )

        style.configure(
            "Treeview.Heading",
            background=COLORS["bg"],
            foreground=COLORS["text"],
            font=FONTS["label"],
            padding=8
        )

        style.map(
            "Treeview",
            background=[("selected", COLORS["primary"])],
            foreground=[("selected", COLORS["fg"])]
        )

        self.event_table = ttk.Treeview(
            self,
            columns=("Name", "Date", "Time", "Location", "RSVP"),
            show="headings",
            height=12
        )

        self.event_table.heading("Name", text="Event")
        self.event_table.heading("Date", text="Date")
        self.event_table.heading("Time", text="Time")
        self.event_table.heading("Location", text="Location")
        self.event_table.heading("RSVP", text="My Response")

        self.event_table.column("Name", width=200)
        self.event_table.column("Date", width=130)
        self.event_table.column("Time", width=120)
        self.event_table.column("Location", width=180)
        self.event_table.column("RSVP", width=130)

        self.event_table.pack(pady=20, padx=20, fill="x")
        self.event_table.bind("<<TreeviewSelect>>", self.select_event)

        buttons = tk.Frame(self, bg=COLORS["bg"])
        buttons.pack(pady=10)

        tk.Button(
            buttons,
            text="Going",
            font=FONTS["button"],
            bg=COLORS["primary"],
            fg=COLORS["fg"],
            command=lambda: self.save_rsvp("going")
        ).pack(side="left", padx=10)

        tk.Button(
            buttons,
            text="Not Going",
            font=FONTS["button"],
            bg=COLORS["error"],
            fg=COLORS["fg"],
            command=lambda: self.save_rsvp("not_going")
        ).pack(side="left", padx=10)

        tk.Button(
            buttons,
            text="Refresh",
            font=FONTS["button"],
            command=self.load_events
        ).pack(side="left", padx=10)

    def load_events(self):
        for item in self.event_table.get_children():
            self.event_table.delete(item)

        events = self.db.get_upcoming_events()

        for event in events:
            response = self.db.get_rsvp(self.member_id, event.id)

            if response == "going":
                response = "Going"
            elif response == "not_going":
                response = "Not Going"
            else:
                response = "No response"

            self.event_table.insert(
                "",
                "end",
                iid=str(event.id),
                values=(
                    event.name,
                    event.date,
                    event.time,
                    event.location,
                    response
                )
            )
        self.selected_event_id = None

    def select_event(self, event):
        selected = self.event_table.selection()

        if selected:
            self.selected_event_id = int(selected[0])

    def save_rsvp(self, response):
        if self.selected_event_id is None:
            messagebox.showwarning("No Event Selected","Please select an event first.")
            return

        self.db.set_rsvp(self.member_id, self.selected_event_id, response)
        messagebox.showinfo("RSVP Saved","Your response has been saved.")
        self.load_events()

    def go_back(self):
        self.controller.show_home()
