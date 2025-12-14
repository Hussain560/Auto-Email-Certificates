"""CSV Handler Module

Manages CSV data operations:
  - Reading and validating recipient lists
  - Email format validation
  - Data cleaning (whitespace, duplicates)
  - Tracking and logging failed email attempts

Expected CSV format:
  name,email
  Ahmed Ali,ahmed@example.com
  Sara Hassan,sara@example.com
"""

import pandas as pd
import logging
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

def validate_csv_structure(df):
    """Validate that the CSV has all required columns.
    
    Args:
        df: pandas DataFrame to validate
        
    Returns:
        bool: True if structure is valid
        
    Raises:
        ValueError: If required columns are missing
    """
    required_columns = {'name', 'email'}
    missing_columns = required_columns - set(df.columns)
    
    if missing_columns:
        raise ValueError(f"Missing required columns: {missing_columns}")
    return True

def validate_email_format(email):
    """Basic email format validation.
    
    Checks for presence of '@' and domain with '.'
    
    Args:
        email: Email address string
        
    Returns:
        bool: True if email appears valid
    """
    return '@' in email and '.' in email.split('@')[1]

def read_recipients(file_path):
    """Read and validate recipient data from CSV file.
    
    Process:
      1. Check file existence
      2. Load CSV with pandas
      3. Validate required columns exist
      4. Clean data (strip whitespace, lowercase emails)
      5. Validate email formats
      6. Remove duplicates based on email address
    
    Args:
        file_path: Path to recipients CSV file
        
    Returns:
        list: List of dicts with 'name' and 'email' keys
        
    Raises:
        FileNotFoundError: If CSV file doesn't exist
        ValueError: If required columns are missing
    """
    try:
        # Verify file exists before attempting to read
        if not Path(file_path).exists():
            raise FileNotFoundError(f"CSV file not found: {file_path}")
        
        # Load CSV into pandas DataFrame
        recipients = pd.read_csv(file_path)
        
        # Ensure required columns are present
        validate_csv_structure(recipients)
        
        # Clean data: remove extra whitespace, normalize email casing
        recipients['name'] = recipients['name'].str.strip()
        recipients['email'] = recipients['email'].str.strip().str.lower()
        
        # Check for invalid email formats and log warnings
        invalid_emails = recipients[~recipients['email'].apply(validate_email_format)]
        if not invalid_emails.empty:
            logging.warning(f"Invalid email formats found: \n{invalid_emails[['name', 'email']]}")
        
        # Identify and remove duplicate email addresses (keep first occurrence)
        duplicates = recipients[recipients.duplicated(subset=['email'], keep='first')]
        if not duplicates.empty:
            logging.warning(f"Duplicate emails found: \n{duplicates[['name', 'email']]}")
        
        recipients = recipients.drop_duplicates(subset=['email'], keep='first')
        
        logging.info(f"Successfully loaded {len(recipients)} recipients from {file_path}")
        return recipients.to_dict(orient='records')
    
    except Exception as e:
        logging.error(f"Error processing CSV file: {str(e)}")
        raise

def get_recipient_count(file_path):
    """Get total number of recipients from CSV.
    
    Args:
        file_path: Path to recipients CSV
        
    Returns:
        int: Number of recipients, or 0 if error occurs
    """
    try:
        df = pd.read_csv(file_path)
        return len(df)
    except Exception as e:
        logging.error(f"Error counting recipients: {str(e)}")
        return 0

def save_failed_emails(failed_recipients, file_path):
    """Save failed email attempts to a CSV file for later retry.
    
    CSV includes: name, email, error message, timestamp
    
    Args:
        failed_recipients: List of dicts with failure details
        file_path: Destination path for failure log CSV
    """
    try:
        # Convert list of dicts to DataFrame and save
        df = pd.DataFrame(failed_recipients)
        df.to_csv(file_path, index=False)
        logging.info(f"Failed email attempts saved to {file_path}")
    except Exception as e:
        logging.error(f"Error saving failed emails to CSV: {str(e)}")