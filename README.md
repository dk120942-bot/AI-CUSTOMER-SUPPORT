# AI Customer Support Bot

An intelligent customer support chatbot powered by Google Gemini AI that provides automated customer service with order tracking and payment management capabilities.

## Features

- **User Authentication**: Secure login and registration system
- **AI-Powered Chat**: Google Gemini integration for intelligent responses
- **FAQ Support**: Quick FAQ lookup for common questions
- **Order Tracking**: Track orders by Order ID (ORD\d+)
- **Payment Tracking**: Track transactions by Transaction ID (TXN\d+)
- **Admin Dashboard**: Comprehensive statistics and management interface
- **Feedback System**: Collect user ratings and feedback

## Prerequisites

- Python 3.8+
- MySQL Server
- Google Gemini API Key

## Installation

1. **Clone the repository**
   ```bash
   cd AI-Customer-Support-Bot
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirement.txt
   ```

4. **Configure environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

5. **Setup the database**
   ```bash
   mysql -u root -p < database/schema.sql
   ```

## Configuration

Create a `.env` file with the following variables:

```env
SECRET_KEY=your_secret_key_here
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=Root@123
DB_NAME=ai_support_bot
GEMINI_API_KEY=your_gemini_api_key
```

## Usage

1. **Start the Flask application**
   ```bash
   python app.py
   ```

2. **Access the application**
   - Open your browser to `http://localhost:5000`
   - Register a new account or login
   - Start chatting with the AI assistant

## Project Structure

```
├── app.py                 # Main Flask application
├── chat.py               # Chat utility functions
├── requirement.txt       # Python dependencies
├── database/
│   └── schema.sql        # Database schema
├── models/
│   ├── user.py          # User model
│   ├── chat.py          # Chat message model
│   └── order.py         # Order model
├── routes/
│   ├── auth.py          # Authentication routes
│   ├── chatbot.py       # Chatbot routes
│   └── admin.py         # Admin dashboard routes
├── static/
│   ├── css/
│   │   └── style.css
│   ├── js/
│   │   └── script.js
│   └── images/
└── templates/
    ├── login.html
    ├── register.html
    ├── chatbot.html
    ├── dashboard.html
    ├── admin.html
    ├── profile.html
    └── base.html
```

## Error Handling

The application includes error handlers for:
- 404 Not Found errors
- 500 Internal Server errors
- Input validation errors
- Database connection errors

## Security Notes

⚠️ **Important**: 
- Never commit `.env` files with real API keys to version control
- Use environment variables for all sensitive configuration
- Enable HTTPS in production
- Hash all passwords using werkzeug.security
- Validate and sanitize all user inputs

## Troubleshooting

### Database Connection Issues
- Ensure MySQL server is running
- Check database credentials in `.env`
- Verify database exists: `mysql -u root -p < database/schema.sql`

### API Key Issues
- Verify GEMINI_API_KEY is valid and active
- Check API quotas and rate limits
- Ensure API is enabled in Google Cloud Console

### Session Issues
- Clear browser cookies
- Ensure SECRET_KEY is set in `.env`
- Check session settings in Flask

## License

This project is provided as-is for educational purposes.
