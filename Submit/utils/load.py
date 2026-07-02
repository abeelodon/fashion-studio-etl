import pandas as pd
from sqlalchemy import create_engine, text
from google.oauth2.service_account import Credentials
from googleapiclient.discovery import build


SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]

SPREADSHEET_ID = "1Z5GWMZK9ce5TCoIPgBU9-cU8FDuz_DDNtz32KmVUnww"
SHEET_NAME = "products"
SERVICE_ACCOUNT_FILE = "google-sheets-api.json"


def save_to_csv(df, filename="products.csv"):
    """Save DataFrame to a CSV file."""
    try:
        df.to_csv(filename, index=False)
        print(f"Data saved to CSV: {filename} ({len(df)} rows)")
    except Exception as e:
        print(f"Error saving to CSV: {e}")
        raise


def save_to_google_sheets(df, spreadsheet_id=SPREADSHEET_ID,
                           sheet_name=SHEET_NAME,
                           service_account_file=SERVICE_ACCOUNT_FILE):
    """Save DataFrame to Google Sheets."""
    try:
        creds = Credentials.from_service_account_file(
            service_account_file, scopes=SCOPES
        )
        service = build("sheets", "v4", credentials=creds)
        sheet = service.spreadsheets()

        # Prepare data: header + rows
        values = [df.columns.tolist()] + df.values.tolist()
        values = [[str(v) for v in row] for row in values]

        body = {"values": values}

        # Clear existing content first
        sheet.values().clear(
            spreadsheetId=spreadsheet_id,
            range=sheet_name,
        ).execute()

        # Write new data
        sheet.values().update(
            spreadsheetId=spreadsheet_id,
            range=f"{sheet_name}!A1",
            valueInputOption="RAW",
            body=body,
        ).execute()

        print(f"Data saved to Google Sheets: {len(df)} rows")

    except FileNotFoundError:
        print(f"Service account file not found: {service_account_file}")
        raise
    except Exception as e:
        print(f"Error saving to Google Sheets: {e}")
        raise


def save_to_postgresql(df, db_url=None):
    """Save DataFrame to PostgreSQL database."""
    try:
        if db_url is None:
            db_url = "postgresql://postgres:nabilajah_5@localhost:5432/fashion_db"

        engine = create_engine(db_url)

        # Test connection
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))

        df.to_sql(
            name="products",
            con=engine,
            if_exists="replace",
            index=False,
        )
        print(f"Data saved to PostgreSQL: {len(df)} rows in table 'products'")

    except Exception as e:
        print(f"Error saving to PostgreSQL: {e}")
        raise


def load(df, csv_filename="products.csv",
         spreadsheet_id=SPREADSHEET_ID,
         sheet_name=SHEET_NAME,
         service_account_file=SERVICE_ACCOUNT_FILE,
         db_url=None):
    """Run all load steps: CSV, Google Sheets, PostgreSQL."""
    try:
        save_to_csv(df, filename=csv_filename)
    except Exception as e:
        print(f"CSV load failed: {e}")

    try:
        save_to_google_sheets(df, spreadsheet_id, sheet_name, service_account_file)
    except Exception as e:
        print(f"Google Sheets load failed: {e}")

    try:
        save_to_postgresql(df, db_url)
    except Exception as e:
        print(f"PostgreSQL load failed: {e}")