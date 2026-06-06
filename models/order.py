"""
Order Model for AI Customer Support Bot
"""

class Order:
    def __init__(self, order_id, user_id, product_name, status):
        self.order_id = order_id
        self.user_id = user_id
        self.product_name = product_name
        self.status = status

    def to_dict(self):
        return {
            'order_id': self.order_id,
            'user_id': self.user_id,
            'product_name': self.product_name,
            'status': self.status
        }

    @staticmethod
    def from_db_row(row):
        """Create Order object from database row"""
        if row:
            return Order(
                order_id=row[0],
                user_id=row[1],
                product_name=row[2],
                status=row[3]
            )
        return None
