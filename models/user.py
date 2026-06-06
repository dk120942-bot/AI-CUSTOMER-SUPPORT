"""
User Model for AI Customer Support Bot
"""

class User:
    def __init__(self, user_id, name, email, password=None):
        self.user_id = user_id
        self.name = name
        self.email = email
        self.password = password

    def to_dict(self):
        return {
            'user_id': self.user_id,
            'name': self.name,
            'email': self.email
        }

    @staticmethod
    def from_db_row(row):
        """Create User object from database row"""
        if row:
            return User(
                user_id=row[0],
                name=row[1],
                email=row[2]
            )
        return None
