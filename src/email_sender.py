"""Email Sender Module

Handles creation and distribution of personalized HTML emails with:
  - Inline header images and social media icons
  - Certificate PDF/PNG attachments
    - Arabic/RTL text support
  - SMTP connection with TLS encryption
  - Error tracking and logging

Email structure uses MIME multipart:
  - Related: for inline images (header, icons)
  - Alternative: for HTML/plain text content
  - Application/Image: for certificate attachment
"""

import smtplib
import logging
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication
from email.mime.image import MIMEImage
from pathlib import Path
from config import (
    EMAIL_HOST,
    EMAIL_PORT,
    EMAIL_HOST_USER,
    EMAIL_HOST_PASSWORD,
    EMAIL_USE_TLS,
    get_email_config
)
from template_handler import render_template
from csv_handler import save_failed_emails
from datetime import datetime

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

def create_email_message(recipient_name, recipient_email, attachment_path):
    """Create a personalized HTML email with inline images and certificate attachment.
    
    Structure:
      - Root: MIMEMultipart('related') - enables inline images
      - Alternative part: HTML content
      - Inline images: header.png, social media icons (with Content-ID)
      - Attachment: Certificate PNG/PDF
    
    Args:
        recipient_name: Recipient's full name for personalization
        recipient_email: Recipient's email address
        attachment_path: Path to certificate file to attach
    Returns:
        MIMEMultipart: Complete email message ready to send
        
    Raises:
        FileNotFoundError: If certificate or template images are missing
    """
    try:
        # Use Arabic email configuration
        email_config = get_email_config()
        
        # Create the root message with 'related' type for inline images
        msg = MIMEMultipart('related')
        msg['From'] = EMAIL_HOST_USER
        msg['To'] = recipient_email
        msg['Subject'] = email_config['subject']

        # Create alternative part (allows HTML + fallback plain text)
        msgAlternative = MIMEMultipart('alternative')
        msg.attach(msgAlternative)

        # Render HTML content from Jinja2 template with personalized data
        html_content = render_template(
            'email_template.html',
            name=recipient_name,
            event_name=email_config['event_name']
        )
        msgAlternative.attach(MIMEText(html_content, 'html', 'utf-8'))

        # Attach header image as inline (referenced in HTML via Content-ID)
        header_path = Path(__file__).parent.parent / 'templates' / 'header.png'
        with open(header_path, 'rb') as img:
            msgImage = MIMEImage(img.read())
            msgImage.add_header('Content-ID', '<header_image>')  # HTML uses cid:header_image
            msgImage.add_header('Content-Disposition', 'inline')
            msg.attach(msgImage)

        # Attach social media icons as inline images
        icons_path = Path(__file__).parent.parent / 'templates' / 'icons'
        icon_files = {
            'twitter_icon': 'x-twitter.jpg',
            'telegram_icon': 'telegram.jpg',
            'linkedin_icon': 'linkedin.png'
        }

        # Embed each social media icon with unique Content-ID
        for cid, filename in icon_files.items():
            with open(icons_path / filename, 'rb') as img:
                icon = MIMEImage(img.read())
                icon.add_header('Content-ID', f'<{cid}>')  # HTML uses cid:twitter_icon, etc.
                icon.add_header('Content-Disposition', 'inline')
                msg.attach(icon)

        # Validate certificate file exists before attaching
        attachment_path = Path(attachment_path)
        if not attachment_path.exists():
            raise FileNotFoundError(f"Certificate not found: {attachment_path}")

        # Attach as image if PNG, otherwise as generic application
        if attachment_path.suffix.lower() == '.png':
            with open(attachment_path, 'rb') as attachment:
                part = MIMEImage(attachment.read(), _subtype='png')
                part.add_header('Content-Disposition', f'attachment; filename="{attachment_path.name}"')
                msg.attach(part)
        else:
            with open(attachment_path, 'rb') as attachment:
                part = MIMEApplication(attachment.read())
                part['Content-Disposition'] = f'attachment; filename="{attachment_path.name}"'
                msg.attach(part)

        return msg

    except Exception as e:
        logging.error(f"Error creating email for {recipient_email}: {str(e)}")
        raise

def send_email(recipient_name, recipient_email, attachment_path):
    """Send a single email via SMTP with TLS encryption.
    
    Args:
        recipient_name: Recipient's full name
        recipient_email: Recipient's email address
        attachment_path: Path to certificate file
    Returns:
        bool: True if email sent successfully
        
    Raises:
        smtplib.SMTPException: For SMTP-related errors
        FileNotFoundError: If certificate file is missing
    """
    try:
        # Build complete email message
        msg = create_email_message(recipient_name, recipient_email, attachment_path)
        
        # Connect to SMTP server and send
        with smtplib.SMTP(EMAIL_HOST, EMAIL_PORT) as server:
            # Enable TLS encryption for secure transmission
            if EMAIL_USE_TLS:
                server.starttls()
            
            # Authenticate with email credentials
            server.login(EMAIL_HOST_USER, EMAIL_HOST_PASSWORD)
            # Send the complete message
            server.send_message(msg)
            
            logging.info(f"Email sent successfully to {recipient_email}")
            return True

    except smtplib.SMTPException as e:
        logging.error(f"SMTP error sending to {recipient_email}: {str(e)}")
        raise
    except Exception as e:
        logging.error(f"Error sending email to {recipient_email}: {str(e)}")
        raise

def send_batch_emails(recipients_data, certificates_dir=None):
    """Send emails to multiple recipients in batch.
    
    Process:
      1. Iterate through each recipient
      2. Locate their certificate file
      3. Send personalized email
      4. Track successes and failures
      5. Save failed attempts to CSV for retry
    
    Args:
        recipients_data: List of dicts with 'name' and 'email' keys
        certificates_dir: Path to certificates folder (optional)
    Returns:
        dict: Summary with 'success', 'failure', and 'total' counts
    """
    # Initialize counters and tracking
    success_count = 0
    failure_count = 0
    failed_recipients = []
    
    # Use default certificates directory if none provided
    if certificates_dir is None:
        certificates_dir = Path(r"C:\Users\albia\CodeRun\Python\Projects\Auto-Email\Certificates")
    else:
        certificates_dir = Path(certificates_dir)
    
    # Log start of batch process
    logging.info(f"Starting batch email process for {len(recipients_data)} recipients (Language: Arabic)")
    logging.info(f"Using certificates directory: {certificates_dir}")
    
    # Process each recipient individually
    for recipient in recipients_data:
        try:
            # Extract name and construct certificate filename
            name = recipient['name'].strip()
            safe_filename = name.replace(' ', '_')  # Match certificate generator naming
            certificate_path = certificates_dir / f"{safe_filename}.png"
            
            # Log attempt
            logging.info(f"Attempting to send email to {recipient['email']} with certificate: {certificate_path}")
            
            if not certificate_path.exists():
                logging.error(f"Certificate not found for {name} at {certificate_path}")
                raise FileNotFoundError(f"Certificate not found for {name}")
            
            # Send email with Arabic template
            send_email(
                recipient_name=name,
                recipient_email=recipient['email'],
                attachment_path=str(certificate_path)
            )
            success_count += 1
            logging.info(f"Successfully sent email to {name} ({recipient['email']})")
            
        except Exception as e:
            failure_count += 1
            error_msg = str(e)
            logging.error(f"Failed to send email to {recipient['email']}: {error_msg}")
            failed_recipients.append({
                'name': recipient['name'],
                'email': recipient['email'],
                'error': error_msg,
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            })
            continue
    
    # Save failed attempts if any
    if failed_recipients:
        failed_emails_path = Path(__file__).parent.parent / 'data' / 'not_sent_emails.csv'
        save_failed_emails(failed_recipients, failed_emails_path)
    
    # Log summary
    logging.info(f"Batch process completed. Success: {success_count}, Failures: {failure_count}")        
    return {
        'success': success_count,
        'failure': failure_count,
        'total': success_count + failure_count
    }