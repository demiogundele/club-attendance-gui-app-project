"""
Fatima - member and event classes, plus the checks for the roster form

I put these in their own file (no Tkinter) so the tests can run
without opening the app window.
"""

import re
from dataclasses import dataclass

# the two types of users. these are the exact words saved in the database
# and what login() gives back as the user's "role"
ROLE_MEMBER = "member"
ROLE_EXECUTIVE = "executive"
ROLES = (ROLE_MEMBER, ROLE_EXECUTIVE)

# this is how each role looks like on screen
ROLE_LABELS = {
    ROLE_MEMBER: "Member",
    ROLE_EXECUTIVE: "VP/Executive",
}

# the words saved when someone RSVPs (going / not going)
# or gets marked at an event (present / absent)
RSVP_GOING = "going"
RSVP_NOT_GOING = "not_going"
RSVP_STATUSES = (RSVP_GOING, RSVP_NOT_GOING)

ATTENDANCE_PRESENT = "present"
ATTENDANCE_ABSENT = "absent"
ATTENDANCE_STATUSES = (ATTENDANCE_PRESENT, ATTENDANCE_ABSENT)

# rules for the add/edit member form
USERNAME_PATTERN = re.compile(r"^[A-Za-z0-9_]{3,20}$")  # 3-20 letters, numbers or _
EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")  # example@something.example
MIN_PASSWORD_LENGTH = 6
MAX_NAME_LENGTH = 60

# stores a member's info and has stuff for showing their role + searching
@dataclass
class Member:
    """One person in the club (a regular member or an exec)."""

    id: int
    username: str
    full_name: str
    email: str
    role: str

    @property
    def is_executive(self):
        """True if this person is an exec."""
        return self.role == ROLE_EXECUTIVE

    @property
    def role_label(self):
        """The role the way it shows up in the app, like 'VP/Executive'."""
        return ROLE_LABELS.get(self.role, self.role)

    def matches(self, search):
        """Checks if the search text is in their username, name, email or role.
        Capitals don't matter, and a blank search matches everyone."""
        search = search.strip().lower()
        if not search:
            return True
        for field in (self.username, self.full_name, self.email, self.role_label):
            if search in field.lower():
                return True
        return False

# each event's info, the poster is the only part you can skip
@dataclass
class Event:
    """A club event. Date is YYYY-MM-DD and time is HH:MM."""

    id: int
    name: str
    date: str
    time: str
    location: str
    poster_path: str = None  # the poster is optional

# checks everything typed in the roster form before it gets saved
def validate_member(username, full_name, email, role, password="", password_required=True):
    """Checks the member form and gives back a list of what's wrong.
    If the list is empty, everything is fine.

    When editing someone, the password can be left blank to keep the old one,
    so the roster page passes password_required=False for that."""
    errors = []

    # username can only have letters, numbers or _
    if not USERNAME_PATTERN.match(username):
        errors.append("Username must be 3-20 characters: letters, numbers or _ only.")

    # name can't be blank or super long
    name = full_name.strip()
    if not name:
        errors.append("Full name is required.")
    elif len(name) > MAX_NAME_LENGTH:
        errors.append(f"Full name must be {MAX_NAME_LENGTH} characters or fewer.")
    # the email has got to at least look like a real one
    if not EMAIL_PATTERN.match(email.strip()):
        errors.append("Please enter a valid email address (e.g. name@mail.utoronto.ca).")
    # has to be either a member or exec
    if role not in ROLES:
        errors.append("Please choose a role.")

    # only check the password if they typed one
    if password or password_required:
        if len(password) < MIN_PASSWORD_LENGTH:
            errors.append(f"Password must be at least {MIN_PASSWORD_LENGTH} characters.")
    # if this is empty the form is good
    return errors