"""
Fatima - Roster page (executives only)

Shows every club member and their role. The execs can add, edit and remove
members. They can change someone's role between Member and VP/Executive.
"""

import tkinter as tk
from tkinter import messagebox, ttk

from app_theme import COLORS, FONTS
from models import validate_member


class RosterPage(tk.Frame):
    """The page where execs manage the club roster."""

    def __init__(self, parent, controller):
        super().__init__(parent, bg=COLORS["bg"])
        self.controller = controller
        self.db = controller.db

        # keeps track of which member is clicked on (None = adding a new one)
        self.selected_id = None

        # this is the title and the back button
        top = tk.Frame(self, bg=COLORS["bg"])
        top.pack(fill="x", padx=20, pady=15)
        tk.Button(top, text="< Back", font=FONTS["body"], command=self.go_back).pack(side="left")
        tk.Label(top, text="Club Roster", font=FONTS["page_header"],
                 bg=COLORS["bg"], fg=COLORS["page_header"]).pack(side="left", padx=20)

        # regular members shouldn't be allowed to see this specific page
        if controller.current_user["role"] != "executive":
            tk.Label(self, text="Only club executives can view the roster.",
                     font=FONTS["subtitle"], bg=COLORS["bg"], fg=COLORS["error"]).pack(pady=40)
            return

        # member table goes on the left. Add/edit form on the right
        left = tk.Frame(self, bg=COLORS["bg"])
        left.pack(side="left", fill="both", expand=True, padx=(20, 10), pady=(0, 20))
        right = tk.Frame(self, bg=COLORS["main"], padx=15, pady=15)
        right.pack(side="right", fill="y", padx=(10, 20), pady=(0, 20))

        self.make_member_list(left)
        self.make_form(right)

        self.refresh_list()
        self.clear_form()

    def make_member_list(self, frame):
        """Makes the search bar and the table of members."""
        # search bar at the top
        search_row = tk.Frame(frame, bg=COLORS["bg"])
        search_row.pack(fill="x", pady=(0, 8))
        self.search_entry = tk.Entry(search_row, font=FONTS["body"])
        self.search_entry.pack(side="left", fill="x", expand=True)
        tk.Button(search_row, text="Search", font=FONTS["body"],
                  command=self.refresh_list).pack(side="left", padx=5)

        # the table that shows all the members (you are only able to pick one at a time)
        self.table = ttk.Treeview(frame, columns=("username", "name", "email", "role"),
                                  show="headings", selectmode="browse")
        # this is the column names
        self.table.heading("username", text="Username")
        self.table.heading("name", text="Full Name")
        self.table.heading("email", text="Email")
        self.table.heading("role", text="Role")
        #this is the coulmn sizes
        self.table.column("username", width=100)
        self.table.column("name", width=150)
        self.table.column("email", width=180)
        self.table.column("role", width=100)
        self.table.pack(fill="both", expand=True)

        # clicking on a member fills in the form with their info
        self.table.bind("<<TreeviewSelect>>", self.member_clicked)

        # shows how many members there are under the table
        self.count_label = tk.Label(frame, text="", font=FONTS["text"],
                                    bg=COLORS["bg"], fg=COLORS["subtitle"])
        self.count_label.pack(anchor="w", pady=(5, 0))

    def make_form(self, frame):
        """Makes the form for adding or editing a member."""
        # the title at the top of the form (changes between "Add" and "Edit")
        self.form_title = tk.Label(frame, text="", font=FONTS["button"],
                                   bg=COLORS["main"], fg=COLORS["text"])
        self.form_title.pack(anchor="w", pady=(0, 10))

        # text boxes for the member's info
        self.username_entry = self.make_entry(frame, "Username")
        self.name_entry = self.make_entry(frame, "Full Name")
        self.email_entry = self.make_entry(frame, "Email")

        # this is the dropdown to pick the role
        tk.Label(frame, text="Role", font=FONTS["label"],
                 bg=COLORS["main"], fg=COLORS["text"]).pack(anchor="w")
        self.role_box = ttk.Combobox(frame, values=["Member", "VP/Executive"], state="readonly")
        self.role_box.pack(fill="x", pady=(2, 8))

        # password box (shows "*" which hides what you type)
        self.password_entry = self.make_entry(frame, "Password")
        self.password_entry.config(show="*")
        # a little note that only shows up when editing someone
        self.password_note = tk.Label(frame, text="", font=FONTS["text"],
                                      bg=COLORS["main"], fg=COLORS["subtitle"])
        self.password_note.pack(anchor="w")
        # the four buttons
        self.add_button = tk.Button(frame, text="Add Member", font=FONTS["label"],
                                    bg=COLORS["primary"], command=self.add_member)
        self.add_button.pack(fill="x", pady=(10, 2))
        self.save_button = tk.Button(frame, text="Save Changes", font=FONTS["label"],
                                     bg="#C9E4DE", command=self.save_changes)
        self.save_button.pack(fill="x", pady=2)
        self.delete_button = tk.Button(frame, text="Remove Member", font=FONTS["label"],
                                       bg="#F7D9C4", command=self.delete_member)
        self.delete_button.pack(fill="x", pady=2)
        tk.Button(frame, text="Clear Form", font=FONTS["label"],
                  command=self.clear_form).pack(fill="x", pady=2)

        # shows errors in red and success messages in normal text
        self.message = tk.Label(frame, text="", font=FONTS["error"], bg=COLORS["main"],
                                fg=COLORS["error"], wraplength=250, justify="left")
        self.message.pack(anchor="w", pady=(10, 0))

    # made this so I don't have to keep making a label and text box for every field    
    def make_entry(self, frame, label_text):
        """Makes a label with a text box under it and returns the text box."""
        tk.Label(frame, text=label_text, font=FONTS["label"],
                 bg=COLORS["main"], fg=COLORS["text"]).pack(anchor="w")
        entry = tk.Entry(frame, font=FONTS["body"])
        entry.pack(fill="x", pady=(2, 8))
        return entry

    def refresh_list(self):
        """Reloads the table from the database (only shows search matches)."""
        search = self.search_entry.get()
        members = self.db.get_all_members()

        # clear the old rows first
        for row in self.table.get_children():
            self.table.delete(row)

        # add every member that matches the search
        # (an empty search box matches everyone)
        shown = 0
        for member in members:
            if member.matches(search):
                self.table.insert("", "end", iid=str(member.id), values=(
                    member.username, member.full_name, member.email, member.role_label))
                shown += 1
        # shows how many members are in the table right now        
        self.count_label.config(text=f"Showing {shown} of {len(members)} members")

    def member_clicked(self, event):
        """Puts the clicked member's info into the form so it can be edited."""
        # this gets the row that was clicked (if nothing was clicked, it just stops)
        selected = self.table.selection()
        if not selected:
            return
        # the row's id is the member's id from the database
        member_id = int(selected[0])
        if member_id == self.selected_id:
            return  # this member is already in the form so do nothing

        # this looks the member and puts their info in the form
        member = self.db.get_member(member_id)
        self.selected_id = member.id
        self.fill_form(member.username, member.full_name, member.email, member.role_label)
        self.set_editing(True)
        self.show_message("")

    def clear_form(self):
        """Empties the form so a new member can be added."""
        # clear all the boxes in the form
        self.selected_id = None
        self.fill_form("", "", "", "Member")
        # this will unhighlight the row in the table if one was clicked
        if self.table.selection():
            self.table.selection_remove(self.table.selection())
        # thsi will make it go back to "Add New Member" mode
        self.set_editing(False)

    def fill_form(self, username, full_name, email, role_label):
        """Puts the given values into the form boxes."""
        # delete what's in each box, then put the new text in
        self.username_entry.delete(0, tk.END)
        self.username_entry.insert(0, username)
        self.name_entry.delete(0, tk.END)
        self.name_entry.insert(0, full_name)
        self.email_entry.delete(0, tk.END)
        self.email_entry.insert(0, email)
        # password always starts empty
        self.password_entry.delete(0, tk.END)
        # pick the role in the dropdown
        self.role_box.set(role_label)

    def set_editing(self, editing):
        """Switches the form between adding and editing a member."""
        # when editing someone - you can save or remove them, but you can't add
        if editing:
            self.form_title.config(text="Edit Member")
            self.password_note.config(text="Leave password blank to keep it.")
            self.add_button.config(state="disabled")
            self.save_button.config(state="normal")
            self.delete_button.config(state="normal")
        # when you are adding someone new -  you can only add
        else:
            self.form_title.config(text="Add New Member")
            self.password_note.config(text="")
            self.add_button.config(state="normal")
            self.save_button.config(state="disabled")
            self.delete_button.config(state="disabled")

    def get_role(self):
        """Turns the dropdown choice into what the database stores."""
        # the dropdown says "VP/Executive" but the database just saves it as "executive"
        if self.role_box.get() == "VP/Executive":
            return "executive"
        return "member"

    def show_message(self, text, error=True):
        """Shows a message under the buttons (red if it's an error)."""
        # only errors show up in red, everything else in normal colour
        if error:
            self.message.config(text=text, fg=COLORS["error"])
        else:
            self.message.config(text=text, fg=COLORS["text"])

    def add_member(self):
        """Checks the form and adds the new member."""
        # get the info from the form
        username = self.username_entry.get().strip()
        full_name = self.name_entry.get().strip()
        email = self.email_entry.get().strip()
        role = self.get_role()
        password = self.password_entry.get()

        # makes sure to check everything is filled in properly
        # if not, show what's wrong
        errors = validate_member(username, full_name, email, role, password)
        if errors:
            self.show_message("\n".join(errors))
            return

        # save them to the database
        # if it fails that means the username is taken
        try:
            self.db.add_member(username, password, full_name, email, role)
        except ValueError as error:
            self.show_message(str(error))
            return

        # it worked, so empty the form and update the table
        self.clear_form()
        self.refresh_list()
        self.show_message(f"Added {full_name} to the roster.", error=False)

    def save_changes(self):
        """Checks the form and saves changes to the selected member."""
        # makes sure to stop if no one is selected
        if self.selected_id is None:
            return

        # get the info from the form
        username = self.username_entry.get().strip()
        full_name = self.name_entry.get().strip()
        email = self.email_entry.get().strip()
        role = self.get_role()
        password = self.password_entry.get()

        # it's okay if the password is empty, it just keeps the old one
        errors = validate_member(username, full_name, email, role, password,
                                 password_required=False)

        # execs can't change their own role
        member = self.db.get_member(self.selected_id)
        is_me = member.id == self.controller.current_user["id"]
        if is_me and role != member.role:
            errors.append("You can't change your own role. Ask another exec to do it.")
        
        # if anything is wrong, show it and stop   
        if errors:
            self.show_message("\n".join(errors))
            return

        # this saves the changes to the database
        try:
            self.db.update_member(self.selected_id, username, full_name, email, role, password)
        except ValueError as error:
            self.show_message(str(error))
            return

        # update the table and say it that it worked
        self.refresh_list()
        self.show_message(f"Saved changes to {full_name}.", error=False)

    def delete_member(self):
        """Asks to confirm, then removes the selected member."""
        # stops if no one is selected
        if self.selected_id is None:
            return

        member = self.db.get_member(self.selected_id)
        # you aren't allowed to delete yourself
        if member.id == self.controller.current_user["id"]:
            self.show_message("You can't remove your own account while logged in.")
            return

        # ask yes or no before deleting to make sure nothing happens by accident
        answer = messagebox.askyesno(
            "Remove Member",
            f"Are you sure you want to remove {member.full_name}?\n"
            "Their RSVPs and attendance will be deleted too.",
        )
        if not answer:
            return
        # deletes them (it will only fail if they're the last exec)
        try:
            self.db.delete_member(member.id)
        except ValueError as error:
            self.show_message(str(error))
            return

        # it worked! so now it clears the form and updates the table
        self.clear_form()
        self.refresh_list()
        self.show_message(f"Removed {member.full_name} from the roster.", error=False)

    def go_back(self):
        """Goes back to the exec home page."""
        # show_home is in Demi's login.py
        self.controller.show_dashboard()

# Run this file on its own to test the roster page (logs in as exec1)
if __name__ == "__main__":
    from database import ClubMeetsDatabase

    # make a window and log in as exec1
    window = tk.Tk()
    window.title("Club Meets - Roster")
    window.geometry("950x600")
    window.db = ClubMeetsDatabase()
    window.current_user = window.db.login("exec1", "321")
    # the back button just closes the window when testing like this
    window.show_home = window.destroy

    # show the roster page and start things off
    RosterPage(window, window).pack(fill="both", expand=True)
    window.mainloop()
