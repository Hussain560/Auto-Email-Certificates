import pandas as pd
from pathlib import Path


def load_csv_with_fallback(input_path):
    """Load CSV with robust delimiter handling for form exports.

    Tries semicolon first (common in Arabic/Excel exports), then comma,
    then auto-detection.
    """
    read_attempts = [
        {"sep": ";", "encoding": "utf-8-sig"},
        {"sep": ",", "encoding": "utf-8-sig"},
        {"sep": None, "engine": "python", "encoding": "utf-8-sig"},
    ]

    last_error = None
    for kwargs in read_attempts:
        try:
            df = pd.read_csv(input_path, **kwargs)
            # A valid parse should produce multiple columns for this dataset.
            if len(df.columns) > 1:
                return df
        except Exception as exc:
            last_error = exc

    if last_error:
        raise last_error
    raise ValueError("Could not parse CSV into multiple columns. Check delimiter/encoding.")

def clean_text(value):
    """Clean text values by removing invisible unicode marks and extra spaces."""
    if pd.isna(value):
        return ""
    text = str(value)
    # Remove common invisible unicode marks that appear in exported form data.
    for ch in ["\u200f", "\u200e", "\ufeff", "\u2060"]:
        text = text.replace(ch, "")
    return " ".join(text.strip().split())


def normalize_english_name(name):
    """Normalize English names to capitalized words while preserving separators."""
    text = clean_text(name)
    if not text:
        return text

    # Apply title-case per space-delimited token, while preserving hyphenated names.
    tokens = []
    for token in text.split(" "):
        parts = token.split("-")
        normalized_parts = []
        for part in parts:
            if not part:
                normalized_parts.append(part)
            else:
                normalized_parts.append(part[0].upper() + part[1:].lower())
        tokens.append("-".join(normalized_parts))

    return " ".join(tokens)


def find_column(columns, include_keywords, exclude_keywords=None):
    """Find a column by checking required and excluded keywords."""
    exclude_keywords = exclude_keywords or []

    for col in columns:
        lowered = clean_text(col).lower()
        if any(k.lower() in lowered for k in include_keywords) and not any(
            k.lower() in lowered for k in exclude_keywords
        ):
            return col
    raise ValueError(f"Could not find matching column for keywords: {include_keywords}")

def extract_name_email(language='en'):
    """
    Extract names and emails from CSV based on language selection.
    
    Args:
        language: 'en' for English or 'ar' for Arabic
    """
    try:
        input_path = Path(r"c:\Users\albia\Downloads\CyberPRO-PT3.csv")
        # Parse CSV robustly (semicolon exports are common in this workflow).
        df = load_csv_with_fallback(input_path)

        # Normalize headers (trim spaces and collapse multiple spaces).
        original_columns = df.columns.tolist()
        normalized_columns = [clean_text(col) for col in original_columns]
        df.columns = normalized_columns
        
        # Select name column based on language
        if language == 'en':
            # Extract English name column
            name_col = find_column(
                df.columns,
                include_keywords=['full name', 'english', '(english)', 'name'],
                exclude_keywords=['عربي', 'arabic']
            )
            print(f"Using English names from column: {name_col}")
        else:
            # Extract Arabic name column
            name_col = find_column(
                df.columns,
                include_keywords=['عربي', 'arabic']
            )
            print(f"Using Arabic names from column: {name_col}")
        
        # Extract email column
        email_col = find_column(
            df.columns,
            include_keywords=['البريد الإلكتروني', 'email']
        )
        
        # Create result dataframe
        result_df = df[[name_col, email_col]].copy()
        result_df.columns = ['name', 'email']
        
        # Keep full names and normalize formatting for certificates.
        if language == 'en':
            result_df['name'] = result_df['name'].apply(normalize_english_name)
        else:
            result_df['name'] = result_df['name'].apply(clean_text)

        # Normalize emails.
        result_df['email'] = result_df['email'].apply(clean_text).str.lower()

        # Remove empty rows and duplicate emails.
        result_df = result_df[(result_df['name'] != '') & (result_df['email'] != '')]
        before_dedup = len(result_df)
        result_df = result_df.drop_duplicates(subset=['email'], keep='first')
        removed_duplicates = before_dedup - len(result_df)
        
        # Save to output file
        output_dir = Path(__file__).parent
        output_dir.mkdir(exist_ok=True)
        output_path = output_dir / 'recipients.csv'
        result_df.to_csv(output_path, index=False, encoding='utf-8')
        
        print(f"Data extracted successfully to {output_path}")
        print(f"Total recipients: {len(result_df)}")
        print(f"Removed duplicate emails: {removed_duplicates}")
        print(f"Language: {'English' if language == 'en' else 'Arabic'}")
        
    except Exception as e:
        print(f"Error: {str(e)}")
        raise

if __name__ == "__main__":
    # Interactive language selection
    print("Select language / اختر اللغة:")
    print("1. English")
    print("2. العربية (Arabic)")
    choice = input("Enter choice (1 or 2): ")
    
    language = 'en' if choice == '1' else 'ar'
    extract_name_email(language)
