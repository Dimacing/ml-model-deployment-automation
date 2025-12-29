import pandas as pd

from scripts.utils.data_utils import load_dataset


def test_load_dataset(tmp_path):
    df = pd.DataFrame(
        {
            "f1": [1.0, 2.0, 3.0],
            "f2": [4.0, 5.0, 6.0],
            "default.payment.next.month": [0, 1, 0],
        }
    )
    path = tmp_path / "data.csv"
    df.to_csv(path, index=False)

    bundle = load_dataset(str(path))
    assert bundle.features.shape == (3, 2)
    assert bundle.labels.shape == (3,)
    assert bundle.feature_names == ["f1", "f2"]
