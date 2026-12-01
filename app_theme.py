"""
A shared colour theme/aesthetic for the Club Meets application.
"""

COLORS = {
    "bg": "#FBF8F1",
    "main": "#FFFFFF",
    "text": "#3A3545",
    "error": "#A33A5A",
    "fg": "#FAEDCB",
    "primary": "#C6DEF1",
    "subtitle": "#6B6578",
    "page_header": "#3A3545",
    "success": "#C9E4DE",
    "accent": "#F2C6DE"
}

FONTS = {
    "page_header": ("Helvetica", 40, "bold", "italic"),
    "subtitle": ("Helvetica", 14),
    "body": ("Helvetica", 13),
    "error": ("Helvetica", 12),
    "text": ("Helvetica", 12),
    "button": ("Helvetica", 14, "bold"),
    "label": ("Helvetica", 12, "bold"),
}

# Remember:
"""
background of window - #FBF8F1 Tk window and page frames 
text - #3A3545 all main text
muted text - #6B6578 greetings, "Welcome to"
borders - #CFC8D9 outlines of things 

primary buttons - #C6DEF1 login, save, etc.
success/going - #C9E4DE Going, success
accent/not going - #F2C6DE Not going, any other accents 
warning/logout - #F7D9C4  Log out, Delete 
highlights - #FAEDCB 
error text - #A33A5A error labels
"""
