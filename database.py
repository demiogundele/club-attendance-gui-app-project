import hashlib

"""
Sources: 
https://medium.com/@moinahmedbgbn/a-basic-login-system-with-python-746a64dc88d6
"""

class ClubMeetsDatabase:
    """
    Database handling for users.
    """
    def __init__(self):
        # fake users for now
        self.users = {
            "member1": {
                "id":1,
                "username":"member1",
                "password":self.password_hide("123"),
                "role": "member"
            },
            "exec1": {
                "id":2,
                "username":"exec1",
                "password":self.password_hide("321"),
                "role": "executive"
            },
        }

    def login(self, username, password):
        """
        Returns a dictionary for user is valid, or None if invalid.
        """
        user = self.users.get(username)
        password_hash = self.password_hide(password)

        if user and user["password"] == password_hash:
            return {"id": user["id"], "username": user["username"], "role": user["role"]}
        return None

    def password_hide(self, password: str):
        return hashlib.md5(password.encode("utf-8")).hexdigest()