"""Offline regression tests for safe dataset downloads."""
import io
import sys
from pathlib import Path
from unittest.mock import patch

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from data import EXPECTED_COLUMNS, download_dataset  # noqa: E402


def test_failed_mirrors_preserve_existing_dataset(tmp_path):
    destination = tmp_path / "heart_data.csv"
    original = b"existing user dataset\n"
    destination.write_bytes(original)

    with patch("data.urlopen", return_value=io.BytesIO(b"not,a,valid,schema\n1,2,3\n")):
        with pytest.raises(RuntimeError, match="Could not download dataset"):
            download_dataset(destination)

    assert destination.read_bytes() == original
    assert sorted(tmp_path.iterdir()) == [destination]


def test_successful_download_replaces_dataset_after_validation(tmp_path):
    destination = tmp_path / "heart_data.csv"
    destination.write_bytes(b"old data\n")
    row = {column: 0 for column in EXPECTED_COLUMNS}
    valid_payload = pd.DataFrame([row] * 1025).to_csv(index=False).encode()

    with patch("data.urlopen", return_value=io.BytesIO(valid_payload)):
        result = download_dataset(destination)

    assert result == destination
    assert pd.read_csv(destination).shape == (1025, len(EXPECTED_COLUMNS))
    assert sorted(tmp_path.iterdir()) == [destination]


def test_replace_failure_preserves_existing_dataset_and_removes_staging(tmp_path):
    destination = tmp_path / "heart_data.csv"
    original = b"existing user dataset\n"
    destination.write_bytes(original)
    row = {column: 0 for column in EXPECTED_COLUMNS}
    valid_payload = pd.DataFrame([row] * 1025).to_csv(index=False).encode()

    with patch("data.urlopen", return_value=io.BytesIO(valid_payload)):
        with patch("data.os.replace", side_effect=OSError("simulated replacement failure")):
            with pytest.raises(RuntimeError, match="Could not download dataset"):
                download_dataset(destination)

    assert destination.read_bytes() == original
    assert sorted(tmp_path.iterdir()) == [destination]
