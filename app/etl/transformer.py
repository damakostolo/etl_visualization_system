import pandas as pd


REQUIRED_COLUMNS = ["event_date", "category", "value", "description"]


def transform_records(dataframe: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    missing_columns = [column for column in REQUIRED_COLUMNS if column not in dataframe.columns]
    if missing_columns:
        raise ValueError(f"Missing required columns: {', '.join(missing_columns)}")

    total_input_rows = len(dataframe)
    df = dataframe[REQUIRED_COLUMNS].copy()

    for column in ["category", "description"]:
        df[column] = df[column].fillna("").astype(str).str.strip()

    df["category"] = df["category"].replace("", "Unknown").str.title()
    df["description"] = df["description"].replace("", "No description")
    df["event_date"] = pd.to_datetime(df["event_date"], errors="coerce").dt.date
    df["value"] = pd.to_numeric(df["value"], errors="coerce")

    valid_mask = df["event_date"].notna() & df["value"].notna() & (df["value"] > 0)
    df = df[valid_mask].copy()
    before_deduplication = len(df)
    df = df.drop_duplicates(subset=REQUIRED_COLUMNS).reset_index(drop=True)

    invalid_rows = total_input_rows - before_deduplication
    duplicate_rows = before_deduplication - len(df)
    failed_count = invalid_rows + duplicate_rows
    return df, failed_count
