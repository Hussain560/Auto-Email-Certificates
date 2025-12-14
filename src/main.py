"""Main Application Entry Point

Provides an interactive CLI menu for:
  1. Generating certificates from recipient CSV
  2. Sending personalized emails with certificates
  3. Exiting the application

Flow:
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
    try:
        # Ensure required paths exist before starting
        if not csv_path.exists():
            raise FileNotFoundError(f"CSV file not found at {csv_path}")
        if not certificates_dir.exists():
            raise FileNotFoundError(f"Certificates directory not found at {certificates_dir}")

        # Set up certificate generator (validates templates exist)
        cert_generator = CertificateGenerator()
        
        # Load recipient list from CSV
        logging.info("Starting certificate generation process")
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
        logging.info("Starting email distribution process")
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

def display_menu():
    """Display interactive menu and handle user input.
    
    Menu options:
      1. Generate Certificates - Create PNG certificates from CSV
      2. Send Emails - Distribute certificates via email
      3. Exit - Close the application
    """
    while True:
        clear_screen()
        print("=" * 40)
        print("Certificate Management System")
        print("=" * 40)
        print("\n1. Generate Certificates")
        print("2. Send Emails")
        print("3. Exit")
        print("\nPlease select an option (1-3):")
        
        choice = input().strip()
        
        if choice == '1':
            clear_screen()
            generate_certificates()
        elif choice == '2':
            clear_screen()
            send_emails()
        elif choice == '3':
            print("\nGoodbye!")
            break
        else:
            print("\nInvalid option. Please try again.")
            input("Press Enter to continue...")

def main():
    display_menu()

if __name__ == "__main__":
    main()