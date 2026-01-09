from db_config import DBConnection

class AuthService:
    def authenticate(self, username, password):
        """
        Authenticates a user by username and password.
        Returns the user's role on success, or None on failure.
        """
        query = "SELECT Role, PasswordHash FROM Users WHERE Username = ?"
        user = DBConnection.fetch_one(query, (username,))

        if user:
            role = user[0]
            stored_hash = user[1]
            
            # Simple password check (In real app, use hashing)
            if password == stored_hash:
                return role
        
        return None
