"""Routes package for AI Customer Support Bot"""

from .auth import init_auth_routes
from .chatbot import init_chatbot_routes
from .admin import init_admin_routes

__all__ = ['init_auth_routes', 'init_chatbot_routes', 'init_admin_routes']
