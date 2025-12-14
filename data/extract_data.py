import pandas as pd
from pathlib import Path

def extract_first_last_arabic(full_arabic_name):
    parts = str(full_arabic_name).strip().split()
    if len(parts) >= 2:
        return f"{parts[0]} {parts[-1]}"
    return full_arabic_name

def extract_name_email():
    try:
        input_path = Path(r"c:\Users\albia\Downloads\ResponsesTO_BE_INSERTED.csv")
        df = pd.read_csv(input_path)
        # Select only Arabic name and email columns (strip spaces from column names)
        arabic_col = [col for col in df.columns if 'عربي' in col][0]
        email_col = [col for col in df.columns if 'البريد الإلكتروني' in col][0]
        result_df = df[[arabic_col, email_col]].copy()
        result_df.columns = ['name', 'email']
        result_df['name'] = result_df['name'].apply(extract_first_last_arabic)
        output_dir = Path(__file__).parent.parent / 'data'
        output_dir.mkdir(exist_ok=True)
        output_path = output_dir / 'recipients.csv'
        result_df.to_csv(output_path, index=False)
        print(f"Data extracted successfully to {output_path}")
    except Exception as e:
        print(f"Error: {str(e)}")

if __name__ == "__main__":
    extract_name_email()
