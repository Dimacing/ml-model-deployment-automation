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


def main() -> None:
    args = parse_args()

    reference = pd.read_csv(args.reference)
    current = pd.read_csv(args.current)

    report = Report(metrics=[DataDriftTable(), DatasetDriftMetric()])
    report.run(reference_data=reference, current_data=current)

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    html_path = out_dir / "drift_report.html"
    json_path = out_dir / "drift_report.json"

    report.save_html(str(html_path))
    json_path.write_text(json.dumps(report.as_dict(), indent=2), encoding="utf-8")

    print(f"Saved drift report to {html_path}")


if __name__ == "__main__":
    main()
