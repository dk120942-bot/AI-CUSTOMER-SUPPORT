"""
Chat History Model for AI Customer Support Bot
"""

class ChatMessage:
    def __init__(self, chat_id, user_id, question, answer):
        self.chat_id = chat_id
        self.user_id = user_id
        self.question = question
        self.answer = answer

    def to_dict(self):
        return {
            'chat_id': self.chat_id,
            'user_id': self.user_id,
            'question': self.question,
            'answer': self.answer
        }

    @staticmethod
    def from_db_row(row):
        """Create ChatMessage object from database row"""
        if row:
            return ChatMessage(
                chat_id=row[0],
                user_id=row[1],
                question=row[2],
                answer=row[3]
            )
        return None
