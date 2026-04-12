"""Configuration Module

Loads environment variables from .env file and validates SMTP settings.

Required .env variables:
  - SMTP_SERVER: SMTP server address (e.g., smtp.gmail.com)
  - SMTP_PORT: SMTP port (typically 587 for TLS)
  - EMAIL_USER: Sender email address
  - EMAIL_PASSWORD: App password for email authentication

Also defines email content constants (subject, message templates).
"""

from dotenv import load_dotenv
import os
import sys

# Load environment variables from .env file
if not load_dotenv():
    print("Error: .env file not found!")
    sys.exit(1)

# Validate that all required environment variables are set
required_vars = ['SMTP_SERVER', 'SMTP_PORT', 'EMAIL_USER', 'EMAIL_PASSWORD']
missing_vars = [var for var in required_vars if not os.getenv(var)]

if missing_vars:
    print(f"Error: Missing required environment variables: {', '.join(missing_vars)}")
    sys.exit(1)

# Email configuration
EMAIL_HOST = os.getenv('SMTP_SERVER')
EMAIL_PORT = int(os.getenv('SMTP_PORT'))
EMAIL_HOST_USER = os.getenv('EMAIL_USER')
EMAIL_HOST_PASSWORD = os.getenv('EMAIL_PASSWORD')
EMAIL_USE_TLS = True

# Email configuration (content is in template)
EVENT_NAME = 'CySA+ - CompTIA Prep Course'
SUBJECT = f'🎉 تهانينا بحصولك على شهادة حضور {EVENT_NAME}!'

def get_email_config():
    """Get email subject and event name.
    
    Note: Email content is now in the HTML template for easier management.
    
    Returns:
        dict: Configuration with subject and event_name
    """
    return {
        'subject': SUBJECT,
        'event_name': EVENT_NAME
    }