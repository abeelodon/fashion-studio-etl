import pandas as pd
import numpy as np


EXCHANGE_RATE = 16000

DIRTY_PATTERNS = {
    "Title": ["Unknown Product"],
    "Rating": ["Invalid Rating / 5", "Not Rated"],
    "Price": ["Price Unavailable", None],
}


def create_dataframe(products):
    """Convert list of product dicts to a pandas DataFrame."""
    try:
        if not products:
            raise ValueError("Product list is empty or None.")
        df = pd.DataFrame(products)
        return df
    except Exception as e:
        print(f"Error creating DataFrame: {e}")
        return None


def clean_price(df):
    """Convert price from USD string to IDR float."""
    try:
        df["Price"] = pd.to_numeric(df["Price"], errors="coerce")
        df["Price"] = df["Price"] * EXCHANGE_RATE
        return df
    except Exception as e:
        print(f"Error cleaning Price column: {e}")
        return df


def clean_rating(df):
    """Extract numeric rating from strings like '4.8 / 5'."""
    try:
        df["Rating"] = df["Rating"].str.extract(r"([\d.]+)").astype(float)
        return df
    except Exception as e:
        print(f"Error cleaning Rating column: {e}")
        return df


def clean_colors(df):
    """Extract numeric color count from strings like '3 Colors'."""
    try:
        df["Colors"] = df["Colors"].str.extract(r"(\d+)").astype("Int64")
        return df
    except Exception as e:
        print(f"Error cleaning Colors column: {e}")
        return df


def clean_size(df):
    """Remove 'Size: ' prefix from size strings."""
    try:
        df["Size"] = df["Size"].str.replace("Size:", "", regex=False).str.strip()
        return df
    except Exception as e:
        print(f"Error cleaning Size column: {e}")
        return df


def clean_gender(df):
    """Remove 'Gender: ' prefix from gender strings."""
    try:
        df["Gender"] = df["Gender"].str.replace("Gender:", "", regex=False).str.strip()
        return df
    except Exception as e:
        print(f"Error cleaning Gender column: {e}")
        return df


def remove_invalid_rows(df):
    """Remove rows with dirty/invalid values."""
    try:
        for col, patterns in DIRTY_PATTERNS.items():
            if col in df.columns:
                for pattern in patterns:
                    if pattern is None:
                        df = df[df[col].notna()]
                    else:
                        df = df[df[col] != pattern]
        return df
    except Exception as e:
        print(f"Error removing invalid rows: {e}")
        return df


def remove_nulls(df):
    """Drop rows with any null values."""
    try:
        df = df.dropna()
        return df
    except Exception as e:
        print(f"Error dropping nulls: {e}")
        return df


def remove_duplicates(df):
    """Drop duplicate rows."""
    try:
        df = df.drop_duplicates()
        return df
    except Exception as e:
        print(f"Error dropping duplicates: {e}")
        return df


def fix_dtypes(df):
    """Ensure correct data types for each column."""
    try:
        df["Price"] = df["Price"].astype(float)
        df["Rating"] = df["Rating"].astype(float)
        df["Colors"] = df["Colors"].astype(np.int64)
        df["Size"] = df["Size"].astype(str)
        df["Gender"] = df["Gender"].astype(str)
        df["Title"] = df["Title"].astype(str)
        df["Timestamp"] = df["Timestamp"].astype(str)
        return df
    except Exception as e:
        print(f"Error fixing dtypes: {e}")
        return df


def transform(products):
    """Run all transformation steps on raw product list."""
    try:
        df = create_dataframe(products)
        if df is None:
            raise ValueError("DataFrame creation failed.")

        df = remove_invalid_rows(df)
        df = clean_price(df)
        df = clean_rating(df)
        df = clean_colors(df)
        df = clean_size(df)
        df = clean_gender(df)
        df = remove_nulls(df)
        df = remove_duplicates(df)
        df = fix_dtypes(df)

        df = df.reset_index(drop=True)
        df.index = df.index + 1

        print(f"Transformation complete. Total clean rows: {len(df)}")
        return df

    except Exception as e:
        print(f"Error during transformation: {e}")
        return None