"""
# Demi - Executive events management page (includes marking present/absent per event)

Executives will have access to an events management page where they can create, edit, and delete events. Each event
will include a name, date, time, location, and optional poster. Any changes will be saved to the database and shown
on the members' events page.
"""

# General code plan notes
"""
Need name, date, time, location, and optional poster - treeview list and slide or modal edit dialog? 
Date/time - format will be YYYY-MM-DD hh:mm:ss, validate at Save, store as ISO text so SQL ORDER BY sorts it correctly 
- use Python datetime.strptime 
Location - free-text entry 
Event Poster with image filetypes - filedialog.askopenfilename
Edit - select row, load into form, edit/delete not allowed until something selected, save label shows create vs 
save changes 
Delete - confirm with askyesno; event's RSVPs/attendance deleted too 
Feedback - status bar and message 
Flow: event created by exec -> shows on members page -> RSVP -> exec marks attendance -> update attendance rate 
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk
from datetime import datetime
from app_theme import COLORS, FONTS

class ExecEventsPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent, bg=COLORS["bg"])
        self.controller = controller
        self.db = controller.db

        self.create_execpage()
        self.refresh_table()

    def create_execpage(self):
        tk.Label(
            self,
            text="Manage Events & Attendance",
            font=FONTS["page_header"],
            bg=COLORS["bg"],
            fg=COLORS["page_header"]
        ).pack(pady=10)

        tk.Label(
            self,
            text="Edit events and member attendance",
            font=FONTS["subtitle"],
            bg=COLORS["bg"],
            fg=COLORS["subtitle"]
        ).pack(pady=5)

        self.tree = ttk.Treeview(self, columns=("Event Name", "Date", "Time", "Location","Event Poster"), show="headings")
        self.tree.pack(fill="both", expand=True, padx=20, pady=10)
        self.tree.heading("Event Name", text="Event Name")
        self.tree.heading("Date", text="Date")
        self.tree.heading("Time", text="Time")
        self.tree.heading("Location", text="Location")
        self.tree.heading("Event Poster", text="Event Poster")
        self.tree.bind("<<TreeviewSelect>>", self.edit_selected)

        self.tree.column("Event Name", width=160, minwidth=100)
        self.tree.column("Date", width=110, minwidth=100)
        self.tree.column("Time", width=110, minwidth=100)
        self.tree.column("Location", width=120, minwidth=100)
        self.tree.column("Event Poster", width=120, minwidth=100)

        actions_frame = tk.Frame(self, bg=COLORS["bg"])
        actions_frame.pack(pady=10)
        # create event button
        self.create = tk.Button(actions_frame, text="Create Event", command=self.create_modal_open)
        self.create.pack(side="left", padx=8)
        # edit event button
        self.edit = tk.Button(actions_frame, text="Edit Event", state="disabled", command=self.edit_modal_open)
        self.edit.pack(side="left", padx=8)
        # delete event button
        self.delete = tk.Button(actions_frame, text="Delete Event", state="disabled", command=self.delete_selected)
        self.delete.pack(side="left", padx=8)
        # marking attendance
        self.attendance = tk.Button(actions_frame, text="Attendance", state="disabled", command=self.attendance_modal_open)
        self.attendance.pack(side="left", padx=8)

        # status bar and back button
        self.label_show = tk.Label(self, text="", bg=COLORS["bg"], fg=COLORS["text"], font=FONTS["body"])
        self.label_show.pack(padx=5)

        tk.Button(
            self,
            text="Back to Dashboard",
            command=self.controller.show_dashboard,
        ).pack(side="bottom", pady=20)

    def edit_selected(self, event):
        selected_row = self.tree.selection()
        if selected_row:
            self.edit.config(state="normal") # this enables the edit button once a row is selected
            self.delete.config(state="normal")
            self.attendance.config(state="normal")
        else:
            self.edit.config(state="disabled")
            self.delete.config(state="disabled")
            self.attendance.config(state="disabled")

    def create_modal_open(self):
        return EditandCreateModal(parent=self, db=self.db, current_data=None, on_save=self.refresh_table)

    def edit_modal_open(self):
        selected = self.tree.selection()
        if not selected:
            return
        event_id = selected[0]
        values = self.tree.item(event_id, "values")
        event_data = {
            "id": event_id,
            "name": values[0],
            "date": values[1],
            "time": values[2],
            "location": values[3],
            "event_poster": values[4],
        }
        EditandCreateModal(parent=self, db=self.db, current_data=event_data, on_save=self.refresh_table)

    def attendance_modal_open(self):
        selected = self.tree.selection()
        if not selected:
            return
        event_id = int(selected[0])
        AttendanceModal(parent=self, db=self.db, event_id=event_id)

    def delete_selected(self):
        selected = self.tree.selection()
        if not selected:
            return
        event_id = selected[0]
        confirm_delete = messagebox.askyesno(
            title="Delete Event Confirmation",
            message=(
                f"Delete event #{event_id}? All connected items will also be deleted."
            ),
            icon="warning"
        )

        if confirm_delete:
            event_id = selected[0]
            self.db.delete_event(event_id)
            self.refresh_table()
            self.label_show.config(
                text=f"Event #{event_id} has been deleted."
            )

    def refresh_table(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        chronological_rows = self.db.get_upcoming_events()

        for row in chronological_rows:
            self.tree.insert(
                "",
                "end",
                iid=str(row.id),
                values=(row.name, row.date, row.time, row.location, row.poster_path or "")
            )

class EditandCreateModal(tk.Toplevel):
    def __init__(self, parent, db, current_data=None, on_save=None):
        super().__init__(parent)
        self.title("Create Event" if current_data is None else "Edit Event")
        self.db = db
        self.current_data = current_data
        self.on_save = on_save
        self.transient(parent) # so it stays on top of the main window
        self.grab_set() # to prevent other interaction with the main window until the modal is closed

        tk.Label(self, text="Event Name", font=FONTS["body"]).grid(row=0, column=0, sticky="e")
        tk.Label(self, text="Date", font=FONTS["body"]).grid(row=1, column=0, sticky="e")
        tk.Label(self, text="Time", font=FONTS["body"]).grid(row=2, column=0, sticky="e")
        tk.Label(self, text="Location", font=FONTS["body"]).grid(row=3, column=0, sticky="e")
        tk.Label(self, text="Event Poster", font=FONTS["body"]).grid(row=4, column=0, sticky="e")

        self.name_entry = tk.Entry(self)
        self.name_entry.grid(row=0, column=1)
        self.date_entry = tk.Entry(self)
        self.date_entry.grid(row=1, column=1)
        self.time_entry = tk.Entry(self)
        self.time_entry.grid(row=2, column=1)
        self.location_entry = tk.Entry(self)
        self.location_entry.grid(row=3, column=1)

        self.event_poster_entry = tk.Entry(self)
        self.event_poster_entry.grid(row=4, column=1)
        tk.Button(self, text="Choose event poster image...", command=self.event_poster).grid(row=4, column=2, padx=5)
        self.preview = tk.Label(self, text="No event poster selected")
        self.preview.grid(row=5, column=0, columnspan=2)

        if current_data:
            self.name_entry.insert(0, current_data["name"])
            self.date_entry.insert(0, current_data["date"])
            self.time_entry.insert(0, current_data["time"])
            self.location_entry.insert(0, current_data["location"])
            self.event_poster_entry.insert(0, current_data["event_poster"])

        save_text = "Save Changes" if current_data else "Create Event"
        tk.Button(self, text=save_text, command=self.save_and_close).grid(row=6, column=0, columnspan=2)

    def event_poster(self):
        filepath = filedialog.askopenfilename(
            parent = self,
            title="Select event poster image",
            filetypes=[("Image Files", "*.jpg *.jpeg *.png")]
        )
        if filepath:
            self.event_poster_entry.delete(0, tk.END)
            self.event_poster_entry.insert(0, filepath)
            pic = Image.open(filepath)
            pic.thumbnail((150,150))
            img = ImageTk.PhotoImage(pic)
            self.preview.config(image=img, text="")
            self.preview.image = img
            return filepath

    def date_time(self, user_input):
        try:
            # this will check format and valid calendar dates
            datetime.strptime(user_input, "%Y-%m-%d %H:%M")
            return True
        except ValueError:
            return False

    def save_and_close(self):
        name = self.name_entry.get().strip()
        time = self.time_entry.get().strip()
        date = self.date_entry.get().strip()
        location = self.location_entry.get().strip()
        event_poster = self.event_poster_entry.get().strip()
        fulldatetime = f"{date} {time}"

        if not name or not time or not date or not location:
            messagebox.showerror("Missing Information", "All required fields must be filled.")
            return

        if not self.date_time(fulldatetime):
            messagebox.showerror("Missing Information", "Date must be YYYY-MM-DD and Time must be HH:MM.")
            return

        if self.current_data is None:
            self.db.add_event(name, date, time, location, event_poster)
        else:
            self.db.update_event(self.current_data["id"], name, date, time, location, event_poster)

        if self.on_save:
            self.on_save()

        self.master.label_show.config(text="Saved Event '{name}'!".format(name=name))
        self.destroy()

class AttendanceModal(tk.Toplevel):
    def __init__(self, parent, db, event_id):
        super().__init__(parent)
        self.title("Mark Event Attendance")
        self.db = db
        self.event_id = event_id
        self.transient(parent)
        self.grab_set()

        # maps member to present or absent via tk.StringVar
        self.attendance_dict = {}

        # get all members and check their rsvp status
        members = self.db.get_all_members()

        for row, member in enumerate(members):
            rsvp_status = self.db.get_rsvp(member.id, self.event_id)
            rsvp_label = f"({rsvp_status})" if rsvp_status else "Did not RSVP."

            # showing their name and rsvp status
            tk.Label(self, text=f"{member.full_name} {rsvp_label}").grid(
                row=row, column=0, padx=10, pady=4, sticky="w"
            )

            lab_var = tk.StringVar(value="absent")
            self.attendance_dict[member.id] = lab_var

            tk.Radiobutton(self, text="Present", variable=lab_var, value="present").grid(
                row=row, column=1, padx=5
            )
            tk.Radiobutton(self, text="Absent", variable=lab_var, value="absent").grid(
                row=row, column=2, padx=5
            )

        tk.Button(self, text="Save Attendance", command=self.save_and_close).grid(
            row=len(members), column=0, columnspan=3, pady=15
        )

    def save_and_close(self):
        for member_id, lab_var in self.attendance_dict.items():
            self.db.mark_attendance(member_id, self.event_id, lab_var.get())

        self.master.label_show.config(text="Attendance saved.", bg=COLORS["bg"], fg=COLORS["text"], font=FONTS["body"])
        self.destroy()

