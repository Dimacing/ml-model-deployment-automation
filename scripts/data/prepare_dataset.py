import argparse
import zipfile
from pathlib import Path
from urllib.parse import urlparse

import pandas as pd
import requests
from sklearn.model_selection import train_test_split

DEFAULT_URL = (
    "https://archive.ics.uci.edu/ml/machine-learning-databases/00350/"
    "default%20of%20credit%20card%20clients.xls"
)
ALLOWED_SCHEMES = {"http", "https"}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Prepare dataset for HW2")
    parser.add_argument("--input", default="", help="Path to local dataset file (.csv/.zip/.xls)")
    parser.add_argument("--url", default=DEFAULT_URL, help="URL to download dataset when --input is empty")
    parser.add_argument("--raw-dir", default="data/raw")
    parser.add_argument("--processed-dir", default="data/processed")
    parser.add_argument("--test-size", type=float, default=0.2)
    parser.add_argument("--random-state", type=int, default=42)
    return parser.parse_args()


def download_dataset(url: str, raw_dir: Path) -> Path:
    raw_dir.mkdir(parents=True, exist_ok=True)
    parsed = urlparse(url)
    if parsed.scheme not in ALLOWED_SCHEMES or not parsed.netloc:
        raise ValueError(f"Unsupported dataset URL: {url}")

    output_path = raw_dir / "credit_default_raw.xls"
    response = requests.get(url, stream=True, timeout=30)
    response.raise_for_status()
    with output_path.open("wb") as handle:
        for chunk in response.iter_content(chunk_size=1024 * 1024):
            if chunk:
                handle.write(chunk)
    return output_path


def load_dataframe(path: Path) -> pd.DataFrame:
    suffix = path.suffix.lower()
    if suffix == ".csv":
        return pd.read_csv(path)
    if suffix == ".zip":
        with zipfile.ZipFile(path, "r") as archive:
            csv_files = [name for name in archive.namelist() if name.lower().endswith(".csv")]
            if not csv_files:
                raise ValueError("ZIP file does not contain CSV files")
            with archive.open(csv_files[0]) as handle:
                return pd.read_csv(handle)
    if suffix in {".xls", ".xlsx"}:
        return pd.read_excel(path, header=1)
    raise ValueError(f"Unsupported file type: {suffix}")


def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    df = df.rename(columns={col: str(col).strip() for col in df.columns})

    for col in list(df.columns):
        lower = col.lower()
        if lower in {"default payment next month", "default.payment.next.month"}:
            df = df.rename(columns={col: "default.payment.next.month"})
    if "ID" in df.columns:
        df = df.drop(columns=["ID"])
    return df


def main() -> None:
    args = parse_args()
    raw_dir = Path(args.raw_dir)
    processed_dir = Path(args.processed_dir)
    processed_dir.mkdir(parents=True, exist_ok=True)

    if args.input:
        input_path = Path(args.input)
        if not input_path.exists():
            raise FileNotFoundError(f"Input file not found: {input_path}")
    else:
        input_path = download_dataset(args.url, raw_dir)

    df = load_dataframe(input_path)
    df = normalize_columns(df)

    if "default.payment.next.month" not in df.columns:
        raise ValueError("Target column not found: default.payment.next.month")

    train_df, test_df = train_test_split(
        df,
        test_size=args.test_size,
        random_state=args.random_state,
        stratify=df["default.payment.next.month"],
    )

    train_df.to_csv(processed_dir / "train.csv", index=False)
    test_df.to_csv(processed_dir / "test.csv", index=False)

    print(f"Saved train to {processed_dir / 'train.csv'}")
    print(f"Saved test to {processed_dir / 'test.csv'}")


if __name__ == "__main__":
    main()
