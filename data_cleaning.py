import pandas as pd
import sqlite3
import logging
import os
from pathlib import Path

# Configure professional logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# Define paths
BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DATA_PATH = BASE_DIR / 'data' / 'raw' / 'mock_corporate_data.csv'
DB_PATH = BASE_DIR / 'data' / 'processed' / 'corporate_warehouse.db'

def extract_data(file_path: Path) -> pd.DataFrame:
    """Extracts raw data from CSV."""
    logging.info(f"Extracting data from {file_path}...")
    try:
        df = pd.read_csv(file_path)
        logging.info(f"Successfully loaded {len(df)} rows.")
        return df
    except FileNotFoundError:
        logging.error("Raw data file not found. Please ensure the CSV exists in data/raw/.")
        raise

def transform_data(df: pd.DataFrame) -> pd.DataFrame:
    """Cleans and transforms the dataframe for BI reporting."""
    logging.info("Starting data transformation process...")
    
    # 1. Normalize column names (lowercase, replace spaces with underscores)
    df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_')
    
    # 2. Handle missing values
    # Fill missing categorical data with 'Unknown'
    categorical_cols = df.select_dtypes(include=['object']).columns
    df[categorical_cols] = df[categorical_cols].fillna('Unknown')
    
    # Fill missing numeric data with the median
    numeric_cols = df.select_dtypes(include=['float64', 'int64']).columns
    df[numeric_cols] = df[numeric_cols].fillna(df[numeric_cols].median())
    
    # 3. Standardize date formats
    if 'initiation_date' in df.columns and 'closing_date' in df.columns:
        df['initiation_date'] = pd.to_datetime(df['initiation_date'], errors='coerce')
        df['closing_date'] = pd.to_datetime(df['closing_date'], errors='coerce')
        
        # 4. Feature Engineering: Calculate Lead-to-Close KPI
        df['lead_to_close_days'] = (df['closing_date'] - df['initiation_date']).dt.days
        
        # Drop rows where dates couldn't be parsed
        df = df.dropna(subset=['initiation_date', 'closing_date'])
        
    logging.info("Data transformation complete.")
    return df

def load_data_to_sqlite(df: pd.DataFrame, db_path: Path, table_name: str = 'corporate_metrics'):
    """Loads the cleaned dataframe into a SQLite database."""
    logging.info(f"Connecting to SQLite database at {db_path}...")
    
    # Ensure the target directory exists
    db_path.parent.mkdir(parents=True, exist_ok=True)
    
    try:
        conn = sqlite3.connect(db_path)
        # Write to SQLite, replacing the table if it already exists
        df.to_sql(table_name, conn, if_exists='replace', index=False)
        logging.info(f"Successfully loaded {len(df)} rows into the '{table_name}' table.")
    except Exception as e:
        logging.error(f"Database insertion failed: {e}")
        raise
    finally:
        conn.close()

def main():
    """Main ETL Pipeline execution."""
    logging.info("=== Starting Corporate BI Pipeline ===")
    
    # If testing without real data, create a mock CSV dynamically
    if not RAW_DATA_PATH.exists():
        logging.warning("Mock data not found. Generating sample data for demonstration...")
        RAW_DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
        mock_data = pd.DataFrame({
            'Transaction ID': ['TXN-01', 'TXN-02', 'TXN-03'],
            'Client Tier': ['Enterprise', 'SMB', None],
            'Initiation Date': ['2023-10-01', '2023-10-15', '2023-11-01'],
            'Closing Date': ['2023-10-15', '2023-10-20', '2023-12-05'],
            'Revenue USD': [15000.50, 2500.00, None]
        })
        mock_data.to_csv(RAW_DATA_PATH, index=False)

    # ETL Steps
    df_raw = extract_data(RAW_DATA_PATH)
    df_clean = transform_data(df_raw)
    load_data_to_sqlite(df_clean, DB_PATH)
    
    logging.info("=== Pipeline Execution Finished ===")

if __name__ == "__main__":
    main()
