from utils.extract import scrape_main
from utils.transform import transform
from utils.load import load


def main():
    print("=" * 50)
    print("ETL Pipeline - Fashion Studio Competitor Data")
    print("=" * 50)

    # ── EXTRACT ───────────────────────────────────────
    print("\n[1/3] Extracting data...")
    raw_data = scrape_main()
    if raw_data is None or len(raw_data) == 0:
        print("Extraction failed or returned no data. Stopping pipeline.")
        return
    print(f"Extraction complete. Raw records: {len(raw_data)}")

    # ── TRANSFORM ─────────────────────────────────────
    print("\n[2/3] Transforming data...")
    df = transform(raw_data)
    if df is None or df.empty:
        print("Transformation failed or returned empty DataFrame. Stopping pipeline.")
        return
    print(df.head())
    print(df.dtypes)

    # ── LOAD ──────────────────────────────────────────
    print("\n[3/3] Loading data...")
    load(df)

    print("\n" + "=" * 50)
    print("ETL Pipeline finished successfully!")
    print("=" * 50)


if __name__ == "__main__":
    main()