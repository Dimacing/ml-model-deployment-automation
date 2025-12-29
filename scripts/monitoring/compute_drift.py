import argparse
import json
from pathlib import Path

import pandas as pd
from evidently.metrics import DataDriftTable, DatasetDriftMetric
from evidently.report import Report


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Compute data drift with Evidently")
    parser.add_argument("--reference", required=True)
    parser.add_argument("--current", required=True)
    parser.add_argument("--out-dir", required=True)
    return parser.parse_args()


def compute_drift(reference_path: str, current_path: str, out_dir: str) -> tuple[Path, Path]:
    reference = pd.read_csv(reference_path)
    current = pd.read_csv(current_path)

    report = Report(metrics=[DataDriftTable(), DatasetDriftMetric()])
    report.run(reference_data=reference, current_data=current)

    out_dir_path = Path(out_dir)
    out_dir_path.mkdir(parents=True, exist_ok=True)

    html_path = out_dir_path / "drift_report.html"
    json_path = out_dir_path / "drift_report.json"

    report.save_html(str(html_path))
    json_path.write_text(json.dumps(report.as_dict(), indent=2), encoding="utf-8")
    return html_path, json_path


def main() -> None:
    args = parse_args()
    html_path, _ = compute_drift(args.reference, args.current, args.out_dir)
    print(f"Saved drift report to {html_path}")


if __name__ == "__main__":
    main()
