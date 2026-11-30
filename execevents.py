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
Event Poster with image filetypes - filedialof.askopenfilename
Edit - select row, load into form, edit/delete not allowed until something selected, save label shows create vs 
save changes 
Delete - confirm with askyesno; event's RSVPs/attendance deleted too 
Feedback - status bar and message 
Flow: event created by exec -> shows on members page -> RSVP -> exec marks attendance -> update attendance rate 
"""

import tkinter as tk
