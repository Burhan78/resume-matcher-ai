
import json

from src.matcher.data_gen import generate_dataset


def test_reproducibility(tmp_path):
    """Two runs with seed 42 must produce identical files."""

    output_1 = tmp_path / "run1"
    output_2 = tmp_path / "run2"

    generate_dataset(output_1, seed=42)
    generate_dataset(output_2, seed=42)

    filenames = [
        "candidates.jsonl",
        "jobs.jsonl",
        "applications.jsonl",
    ]

    for filename in filenames:
        file_1 = (output_1 / filename).read_bytes()
        file_2 = (output_2 / filename).read_bytes()

        assert file_1 == file_2


def test_dataset_counts(tmp_path):
    """Check that all datasets contain the required records."""

    generate_dataset(tmp_path, seed=42)

    expected = {
        "candidates.jsonl": 300,
        "jobs.jsonl": 60,
        "applications.jsonl": 1200,
    }

    for filename, expected_count in expected.items():

        filepath = tmp_path / filename

        records = [
            json.loads(line)
            for line in filepath.read_text(encoding="utf-8").splitlines()
        ]

        assert len(records) == expected_count


def test_application_outcomes(tmp_path):
    """Shortlisted values must be either 0 or 1."""

    generate_dataset(tmp_path, seed=42)

    filepath = tmp_path / "applications.jsonl"

    applications = [
        json.loads(line)
        for line in filepath.read_text(encoding="utf-8").splitlines()
    ]

    assert all(
        application["shortlisted"] in (0, 1)
        for application in applications
    )


def test_unique_applications(tmp_path):
    """Each candidate-job pair should be unique."""

    generate_dataset(tmp_path, seed=42)

    filepath = tmp_path / "applications.jsonl"

    applications = [
        json.loads(line)
        for line in filepath.read_text(encoding="utf-8").splitlines()
    ]

    pairs = [
        (app["candidate_id"], app["job_id"])
        for app in applications
    ]

    assert len(pairs) == len(set(pairs))
