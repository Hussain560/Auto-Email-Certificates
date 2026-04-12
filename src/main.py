"""Main Application Entry Point

Provides an interactive CLI menu for:
  1. Selecting language (Arabic/English)
  2. Generating certificates from recipient CSV
  3. Sending personalized emails with certificates
  4. Exiting the application

Flow:
  - Select language
  - Display menu options
  - Handle user input
  - Execute selected operation
  - Show results and return to menu
"""

from csv_handler import read_recipients
from email_sender import send_batch_emails
from certificate_generator import CertificateGenerator
from pathlib import Path
import logging
import os

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# Define absolute paths
BASE_DIR = Path(__file__).parent.parent
csv_path = BASE_DIR / 'data' / 'recipients.csv'
certificates_dir = BASE_DIR / 'Certificates'

# Global language setting
SELECTED_LANGUAGE = 'ar'  # Default to Arabic

def clear_screen():
    """Clear the terminal screen (Windows/Unix compatible)."""
    os.system('cls' if os.name == 'nt' else 'clear')

def generate_certificates():
    """Generate certificates for all recipients in the CSV.
    
    Process:
      1. Read recipients from CSV
      2. Initialize certificate generator
      3. Generate PNG for each recipient
      4. Log success/failure for each certificate
    """
    global SELECTED_LANGUAGE
    try:
        # Ensure required paths exist before starting
        if not csv_path.exists():
            raise FileNotFoundError(f"CSV file not found at {csv_path}")
        if not certificates_dir.exists():
            raise FileNotFoundError(f"Certificates directory not found at {certificates_dir}")

        # Set up certificate generator (validates templates exist)
        cert_generator = CertificateGenerator(language=SELECTED_LANGUAGE)
        
        # Load recipient list from CSV
        logging.info(f"Starting certificate generation process (Language: {SELECTED_LANGUAGE})")
        recipients = read_recipients(csv_path)
        
        # Generate a certificate for each recipient
        for recipient in recipients:
            try:
                cert_generator.generate_certificate(recipient['name'])
                logging.info(f"Generated certificate for {recipient['name']}")
            except Exception as e:
                logging.error(f"Failed to generate certificate for {recipient['name']}: {str(e)}")
                continue

        print("\nCertificate Generation Complete!")
        input("\nPress Enter to return to main menu...")

    except Exception as e:
        logging.error(f"Process failed: {str(e)}")
        input("\nPress Enter to return to main menu...")

def send_emails():
    """Send emails to all recipients with certificate attachments.
    
    Process:
      1. Read recipients from CSV
      2. Send batch emails (with inline images + certificates)
      3. Display success/failure summary
      4. Log failed attempts to not_sent_emails.csv
    """
    try:
        # Load recipient list
        recipients = read_recipients(csv_path)
        logging.info("Starting email distribution process (Language: Arabic)")
        # Send emails in batch and collect results
        results = send_batch_emails(recipients, certificates_dir)

        # Print summary
        print("\nProcess Summary:")
        print("-" * 25)
        print(f"✓ Successful: {results['success']}")
        print(f"✗ Failed: {results['failure']}")
        print(f"Total attempted: {results['total']}")
        
        input("\nPress Enter to return to main menu...")

    except Exception as e:
        logging.error(f"Process failed: {str(e)}")
        input("\nPress Enter to return to main menu...")

def select_language():
    """Display language selection menu and set global language."""
    global SELECTED_LANGUAGE
    clear_screen()
    print("=" * 40)
    print("  Select Language / اختر اللغة")
    print("=" * 40)
    print("\n1. English")
    print("2. العربية (Arabic)")
    print("\nPlease select a language (1-2):")
    
    while True:
        choice = input().strip()
        
        if choice == '1':
            SELECTED_LANGUAGE = 'en'
            print("\nLanguage set to: English")
            break
        elif choice == '2':
            SELECTED_LANGUAGE = 'ar'
            print("\nاللغة المختارة: العربية")
            break
        else:
            print("\nInvalid option. Please enter 1 or 2.")
    
    input("\nPress Enter to continue...")

def display_menu():
    """Display interactive menu and handle user input.
    
    Menu options:
      0. Change Language - Switch between Arabic/English
      1. Generate Certificates - Create PNG certificates from CSV
      2. Send Emails - Distribute certificates via email
      3. Exit - Close the application
    """
    global SELECTED_LANGUAGE
    
    while True:
        clear_screen()
        lang_display = "English" if SELECTED_LANGUAGE == 'en' else "العربية"
        print("=" * 40)
        print("Certificate Management System")
        print(f"Current Language: {lang_display}")
        print("=" * 40)
        print("\n0. Change Language / تغيير اللغة")
        print("1. Generate Certificates")
        print("2. Send Emails")
        print("3. Exit")
        print("\nPlease select an option (0-3):")
        
        choice = input().strip()
        
        if choice == '0':
            select_language()
        elif choice == '1':
            clear_screen()
            generate_certificates()
        elif choice == '2':
            clear_screen()
            send_emails()
        elif choice == '3':
            print("\nGoodbye! / مع السلامة!")
            break
        else:
            print("\nInvalid option. Please try again.")
            input("Press Enter to continue...")

def main():
    # Initial language selection
    select_language()
    # Display main menu
    display_menu()

if __name__ == "__main__":
    main()