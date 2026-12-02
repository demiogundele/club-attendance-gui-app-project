"""
Fatima - database file for roster page

This sotres everything everything the app needs (members, events, RSVPs and attendance).

Sources:
https://medium.com/@moinahmedbgbn/a-basic-login-system-with-python-746a64dc88d6

"""

import hashlib
import sqlite3
from datetime import date

from models import Event, Member


class ClubMeetsDatabase:
    """Saves and loads the app's data."""

    def __init__(self, db_path="club_meets.db"):
        self.conn = sqlite3.connect(db_path)
        self.create_tables()

        # When the app runs for the first time there are no users yet,
        # so we add one exec and one member account to be able to log in
        if len(self.get_all_members()) == 0:
            self.add_member("exec1", "321", "Example Executive", "exec1@example.com", "executive")
            self.add_member("member1", "123", "Example Member", "member1@example.com", "member")

    def create_tables(self):
        """Creates the tables the first time the app runs."""
        # this is basically able for everyone who can log in
        self.conn.execute("""CREATE TABLE IF NOT EXISTS members (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT,
            full_name TEXT,
            email TEXT,
            role TEXT)""")

        # so this saves the events execs create ( and the poster is optional)
        self.conn.execute("""CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            date TEXT,
            time TEXT,
            location TEXT,
            poster_path TEXT)""")

        # execs can decide on going / not going for each event
        # (there can only be one answer per member per event)
        self.conn.execute("""CREATE TABLE IF NOT EXISTS rsvps (
            member_id INTEGER,
            event_id INTEGER,
            status TEXT,
            PRIMARY KEY (member_id, event_id))""")

        # this part keeps track of who actuallly showed up to each event
        self.conn.execute("""CREATE TABLE IF NOT EXISTS attendance (
            member_id INTEGER,
            event_id INTEGER,
            status TEXT,
            PRIMARY KEY (member_id, event_id))""")
        self.conn.commit()

    def close(self):
        """Closes the database."""
        self.conn.close()

    # ---------- Login ----------

    def password_hide(self, password):
        """Scrambles up the password so the real password isn't saved."""
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    def login(self, username, password):
        """Checks if the username and password match an account.
        It gives back the user's id, username and role, or None if it's wrong."""

        row = self.conn.execute(
            "SELECT id, username, role FROM members WHERE username = ? AND password = ?",
            (username, self.password_hide(password)),
        ).fetchone()
        if row is None:
            return None
        return {"id": row[0], "username": row[1], "role": row[2]}

    # ---------- Members (Roster page) ----------

    def get_all_members(self):
        """Gets everyone in the club, with execs listed at the top."""
        rows = self.conn.execute(
            "SELECT id, username, full_name, email, role FROM members ORDER BY role, full_name"
        ).fetchall()

        members = []
        for row in rows:
            members.append(Member(row[0], row[1], row[2], row[3], row[4]))
        return members

    def get_member(self, member_id):
        """Looks up one member by their id (None if they don't exist)."""
        row = self.conn.execute(
            "SELECT id, username, full_name, email, role FROM members WHERE id = ?",
            (member_id,),
        ).fetchone()
        if row is None:
            return None
        return Member(row[0], row[1], row[2], row[3], row[4])

    def count_executives(self):
        """Returns how many executives there are."""
        row = self.conn.execute(
            "SELECT COUNT(*) FROM members WHERE role = 'executive'"
        ).fetchone()
        return row[0]

    def username_taken(self, username, member_id=None):
        """Returns True if a different member already has this username."""
        row = self.conn.execute(
            "SELECT id FROM members WHERE username = ?", (username,)
        ).fetchone()
        if row is None:
            return False
        if row[0] == member_id:
            return False
        return True

    def add_member(self, username, password, full_name, email, role):
        """Adds a new member and returns their id."""
        if self.username_taken(username):
            raise ValueError("That username is already taken.")

        cursor = self.conn.execute(
            "INSERT INTO members (username, password, full_name, email, role) "
            "VALUES (?, ?, ?, ?, ?)",
            (username, self.password_hide(password), full_name, email, role),
        )
        self.conn.commit()
        return cursor.lastrowid

    def update_member(self, member_id, username, full_name, email, role, password=""):
        """Changes a member's details. A blank password keeps the old one."""
        if self.username_taken(username, member_id):
            raise ValueError("That username is already taken.")

        # i can't demote the last exec or no one will be able to manage the club
        member = self.get_member(member_id)
        if member.role == "executive" and role != "executive":
            self.check_not_last_executive()

        self.conn.execute(
            "UPDATE members SET username = ?, full_name = ?, email = ?, role = ? WHERE id = ?",
            (username, full_name, email, role, member_id),
        )
        # only change the password if they actually typed a new one
        if password:
            self.conn.execute(
                "UPDATE members SET password = ? WHERE id = ?",
                (self.password_hide(password), member_id),
            )
        self.conn.commit()

    def delete_member(self, member_id):
        """Removes a member (their RSVPs and attendance are removed too)."""
        member = self.get_member(member_id)
        if member.role == "executive":
            self.check_not_last_executive()

        # also delete their rsvps and attendance
        self.conn.execute("DELETE FROM members WHERE id = ?", (member_id,))
        self.conn.execute("DELETE FROM rsvps WHERE member_id = ?", (member_id,))
        self.conn.execute("DELETE FROM attendance WHERE member_id = ?", (member_id,))
        self.conn.commit()

    def check_not_last_executive(self):
        """Stops the club from ending up with no executives."""
        if self.count_executives() <= 1:
            raise ValueError("The club must have at least one executive.")

    # ---------- Events ----------

    def add_event(self, name, event_date, event_time, location, poster_path=None):
        """Adds an event and returns its id. Date is YYYY-MM-DD, time is HH:MM."""
        cursor = self.conn.execute(
            "INSERT INTO events (name, date, time, location, poster_path) VALUES (?, ?, ?, ?, ?)",
            (name, event_date, event_time, location, poster_path),
        )
        self.conn.commit()
        return cursor.lastrowid

    def update_event(self, event_id, name, event_date, event_time, location, poster_path=None):
        """Changes an event's details."""
        self.conn.execute(
            "UPDATE events SET name = ?, date = ?, time = ?, location = ?, poster_path = ? "
            "WHERE id = ?",
            (name, event_date, event_time, location, poster_path, event_id),
        )
        self.conn.commit()

        # for when an event gets cancelled (shown on the exec events page)
    def delete_event(self, event_id):
        """Deletes an event (its RSVPs and attendance are removed too)."""
        # also delete the rsvps and attendance for this event
        self.conn.execute("DELETE FROM events WHERE id = ?", (event_id,))
        self.conn.execute("DELETE FROM rsvps WHERE event_id = ?", (event_id,))
        self.conn.execute("DELETE FROM attendance WHERE event_id = ?", (event_id,))
        self.conn.commit()

# gets one event, like when an exec clicks on it to edit
    def get_event(self, event_id):
        """Returns one Event, or None if not found."""
        row = self.conn.execute("SELECT * FROM events WHERE id = ?", (event_id,)).fetchone()
        if row is None:
            return None
        return Event(row[0], row[1], row[2], row[3], row[4], row[5])

    def get_upcoming_events(self):
        """Returns events from today onwards, soonest first."""
        today = date.today().isoformat()
        rows = self.conn.execute(
            "SELECT * FROM events WHERE date >= ? ORDER BY date, time", (today,)
        ).fetchall()
        events = []
        for row in rows:
            events.append(Event(row[0], row[1], row[2], row[3], row[4], row[5]))
        return events

    # ---------- RSVPs and attendance ----------

    # this runs when a member clicks Going or Not Going. 
    # If they already answered before, their old response gets repalced    
    def set_rsvp(self, member_id, event_id, status):
        """Saves "going" or "not_going" for a member (replaces any old answer)."""
        self.conn.execute(
            "INSERT OR REPLACE INTO rsvps (member_id, event_id, status) VALUES (?, ?, ?)",
            (member_id, event_id, status),
        )
        self.conn.commit()

    # this lets the events page show what the member already picked    
    def get_rsvp(self, member_id, event_id):
        """Returns the member's RSVP for an event, or None."""
        row = self.conn.execute(
            "SELECT status FROM rsvps WHERE member_id = ? AND event_id = ?",
            (member_id, event_id),
        ).fetchone()
        if row is None:
            return None
        return row[0]

    # Execs use this after the event to mark who was there or who wasn't
    def mark_attendance(self, member_id, event_id, status):
        """Marks a member "present" or "absent" for an event."""
        self.conn.execute(
            "INSERT OR REPLACE INTO attendance (member_id, event_id, status) VALUES (?, ?, ?)",
            (member_id, event_id, status),
        )
        self.conn.commit()

    # this is used by the attendance pages to the past events of the member
    def get_attendance_history(self, member_id):
        """
        Returns a list of (event name, date, status) for one member,
        newest first.
        """
        return self.conn.execute(
            "SELECT events.name, events.date, attendance.status "
            "FROM attendance JOIN events ON events.id = attendance.event_id "
            "WHERE attendance.member_id = ? ORDER BY events.date DESC",
            (member_id,),
        ).fetchall()