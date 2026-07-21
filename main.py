from pathlib import Path

import pandas as pd

DATA_PATH = Path(__file__).parent / "data" / "raw_customers.csv"


def load_raw_data(path: Path) -> pd.DataFrame:
    return pd.read_csv(path)


def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    cleaned = df.copy()

    # Normalize column names
    cleaned.columns = (
        cleaned.columns.str.strip().str.lower().str.replace(" ", "_", regex=False)
    )

    # Strip whitespace from string columns
    str_cols = cleaned.select_dtypes(include=["object", "string"]).columns
    for col in str_cols:
        cleaned[col] = cleaned[col].astype("string").str.strip()

    # Drop rows missing required identity fields
    cleaned = cleaned.dropna(subset=["name", "email"])
    cleaned = cleaned[cleaned["name"].ne("") & cleaned["email"].ne("")]

    # Coerce types and drop invalid values
    cleaned["age"] = pd.to_numeric(cleaned["age"], errors="coerce")
    cleaned = cleaned[cleaned["age"].between(0, 120)]

    cleaned["signup_date"] = pd.to_datetime(cleaned["signup_date"], errors="coerce")
    cleaned = cleaned.dropna(subset=["signup_date"])

    # Normalize city casing; fill missing cities
    cleaned["city"] = cleaned["city"].str.title().fillna("Unknown")

    # Keep a basic email shape
    cleaned = cleaned[cleaned["email"].str.contains(r"^[^@]+@[^@]+\.[^@]+$", na=False)]

    # Remove duplicate people (same name + email)
    cleaned = cleaned.drop_duplicates(subset=["name", "email"])

    return cleaned.reset_index(drop=True)


def main() -> None:
    raw = load_raw_data(DATA_PATH)
    print("Raw data:")
    print(raw)
    print()

    cleaned = clean_data(raw)
    print("Cleaned data:")
    print(cleaned)
    print()
    print(f"Rows: {len(raw)} raw -> {len(cleaned)} cleaned")


if __name__ == "__main__":
    main()
