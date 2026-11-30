class ClubMeetsDatabase:
    """
    Database handling for users.
    """
    def __init__(self):
        # fake users for now
        self.users = {
            "member1": {"id":1, "username":"member1", "password":"123", "role": "member"},
            "exec1": {"id":2, "username":"exec1", "password":"321", "role": "executive"},
        }

    def login(self, username, password):
        """
        Returns a dictionary for user is valid, or None if invalid.
        """
        user = self.users.get(username)
        if user and user["password"] == password:
            return {"id": user["id"], "username": user["username"], "role": user["role"]}
        return None