"""
Chat utility functions for AI Customer Support Bot
"""

def format_message(message):
    """Format user message for processing"""
    return message.strip().lower()

def extract_transaction_id(message):
    """Extract transaction ID from message"""
    import re
    match = re.search(r'TXN\d+', message.upper())
    return match.group() if match else None

def extract_order_id(message):
    """Extract order ID from message"""
    import re
    match = re.search(r'ORD\d+', message.upper())
    return match.group() if match else None

def generate_faq_prompt(message):
    """Generate FAQ search prompt"""
    return f"SELECT answer FROM faq WHERE question LIKE '%{message}%'"

def generate_ai_prompt(message, context=""):
    """Generate AI prompt for Gemini"""
    prompt = f"""
You are an AI Customer Support Assistant.

Your responsibilities:

- Answer customer support questions.
- Help with service-related queries.
- Help with order-related queries.
- Help with payment-related queries.
- Answer general AI questions like ChatGPT.
- Be friendly and professional.
- Keep answers clear and concise.
- If the user asks for coding help, provide code examples.
- If the user asks about technology, explain in simple language.
- If the user asks about orders or payments, guide them politely.

{context}

User Question:
{message}
"""
    return prompt
