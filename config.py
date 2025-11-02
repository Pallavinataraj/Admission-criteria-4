import os

# Environment variables for production settings
SENTRY_DSN = os.environ.get('SENTRY_DSN', None)  # Replace with actual DSN from Sentry
FLASK_ENV = os.environ.get('FLASK_ENV', 'development')
SECRET_KEY = os.environ.get('SECRET_KEY', 'your-secret-key-here')  # Use a strong secret key in production

# Other config variables can be added here as needed
MAIL_USERNAME = os.environ.get('MAIL_USERNAME', 'your-email@gmail.com')
MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD', 'your-app-password')
MAIL_DEFAULT_SENDER = os.environ.get('MAIL_DEFAULT_SENDER', 'noreply@college.edu')
