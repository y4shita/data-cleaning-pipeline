import os
import pandas as pd
import numpy as np

def load_data(filepath):
    print(f"📦 Loading data from: {filepath}")
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Data file not found at {filepath}")
    return pd.read_csv(filepath)

def remove_duplicates(df):
    print("\n--- Step 1: Handling Duplicates ---")
    initial_rows = len(df)
    
    # Remove exact row duplicates
    df = df.drop_duplicates()
    
    # Remove partial duplicates (same user_id, keep the last updated record)
    df = df.drop_duplicates(subset=['user_id'], keep='last')
    
    removed = initial_rows - len(df)
    print(f"✅ Removed {removed} duplicate rows.")
    return df

def fix_formats_and_whitespace(df):
    print("\n--- Step 2: Standardizing Text Formats ---")
    # Clean up names: strip spaces and convert to Title Case
    df['name'] = df['name'].astype(str).str.strip().str.title()
    
    # Clean up emails: strip spaces and lowercase
    df['email'] = df['email'].astype(str).str.strip().str.lower()
    
    # Handle the 'nan' strings that might have been cast from actual NaNs
    df['email'] = df['email'].replace('nan', np.nan)
    print("✅ Text spacing and casing standardized.")
    return df

def handle_missing_values(df):
    print("\n--- Step 3: Managing Missing Values ---")
    # 1. Critical Column: If email is missing, we drop the record
    initial_rows = len(df)
    df = df.dropna(subset=['email'])
    dropped = initial_rows - len(df)
    print(f"⚠️ Dropped {dropped} rows due to missing critical data (email).")
    
    # 2. Non-Critical Column: Fill missing age with the median age
    missing_ages = df['age'].isna().sum()
    if missing_ages > 0:
        median_age = df['age'].median()
        df['age'] = df['age'].fillna(median_age)
        print(f"🩹 Imputed {missing_ages} missing age values with median age ({median_age}).")
        
    return df

def validate_and_parse_dates(df):
    print("\n--- Step 4: Structural Date Validation ---")
    # Coerce mixed formats into standard YYYY-MM-DD. Invalid formats become NaT (Not a Time)
    df['signup_date'] = pd.to_datetime(df['signup_date'], errors='coerce')
    
    # Drop rows where dates were completely corrupted and couldn't be parsed
    initial_rows = len(df)
    df = df.dropna(subset=['signup_date'])
    dropped = initial_rows - len(df)
    
    print(f"📅 Dates parsed. Dropped {dropped} rows due to unparseable dates.")
    return df

def remove_outliers(df):
    print("\n--- Step 5: Logical Bounds Validation ---")
    # Ensure age falls within realistic human boundaries (e.g., 18 to 100 for this dataset)
    initial_rows = len(df)
    df = df[(df['age'] >= 18) & (df['age'] <= 100)]
    
    # Convert age to integer type now that it's clean and full
    df['age'] = df['age'].astype(int)
    
    dropped = initial_rows - len(df)
    print(f"🛑 Removed {dropped} rows containing age anomalies/outliers.")
    return df

def main():
    raw_path = 'data/raw_users.csv'
    clean_path = 'data/clean_users.csv'
    
    # Run the pipeline sequentially
    df = load_data(raw_path)
    df = remove_duplicates(df)
    df = fix_formats_and_whitespace(df)
    df = handle_missing_values(df)
    df = validate_and_parse_dates(df)
    df = remove_outliers(df)
    
    # Save output
    df.to_csv(clean_path, index=False)
    print(f"\n🚀 Pipeline complete! Clean data saved to: {clean_path}")
    print(f"Final clean dataset shape: {df.shape}")

if __name__ == "__main__":
    main()